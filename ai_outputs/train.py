"""
Train a vision policy on the IL demos (behavior cloning).

    conda activate mae345-il
    python ai_outputs/train.py                                  # ResNet-18 classifier, defaults below
    python ai_outputs/train.py --arch mobilenet_v3_small        # faster at flight time
    python ai_outputs/train.py --mode regress                   # regression on [vx, vy, vz, yaw_rate]
    python ai_outputs/train.py --state-keys vy,roll             # also feed (some of) the state

Saves checkpoints/<name>.pt (best validation epoch) with everything flying needs:
model weights, data stats (crop, image size, normalization, action set) and the
model config. Also writes checkpoints/<name>_history.json for plots / slides.

Robustness to demo day's lighting change and recoloured obstacles comes from the
extra photometric augmentation in `strong_photometric_aug` (training only, so
the flight-time preprocessing is unchanged).
"""

import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent  # repo root: dataloader.py, il_dataset/, checkpoints/
sys.path.insert(0, str(ROOT))

import argparse
import itertools
import json
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from dataloader import (create_dataloaders, split_trials, CrazyflieILDataset, IMAGENET_MEAN, IMAGENET_STD,
                        MIRROR_ACTION, _action_key)
from torch.utils.data import DataLoader
from policy_model import build_model, select_state, nearest_action_class, denormalize_actions
from robust_aug import robust_gpu_aug


def pick_device(name):
    if name != 'auto':
        return torch.device(name)
    if torch.cuda.is_available():
        return torch.device('cuda')
    if torch.backends.mps.is_available():
        return torch.device('mps')
    return torch.device('cpu')


# ------------------------------------------------------- extra augmentation
_PERMS = torch.tensor(list(itertools.permutations(range(3))))  # row 0 = identity


def strong_photometric_aug(x, p_perm=0.3, p_gray=0.2, p_noise=0.3):
    """Per-sample lighting / colour changes on a normalized [B,3,H,W] batch.

    On top of the loader's mild ColorJitter:
      * gamma + brightness + per-channel gain  -> a different lighting setup
      * RGB channel permutation, grayscale     -> obstacles of a different colour
      * sensor noise                           -> analog video noise
    The labels don't change, so nothing about left/right is affected.
    """
    B, dev = x.shape[0], x.device
    mean = torch.tensor(IMAGENET_MEAN, device=dev).view(1, 3, 1, 1)
    std = torch.tensor(IMAGENET_STD, device=dev).view(1, 3, 1, 1)
    x = (x * std + mean).clamp(0, 1)

    # Colour: shuffle channels on some samples, grayscale on others
    idx = torch.randint(0, 6, (B,), device=dev)
    idx[torch.rand(B, device=dev) >= p_perm] = 0
    x = x[torch.arange(B, device=dev)[:, None], _PERMS.to(dev)[idx]]
    gray = (0.299 * x[:, 0:1] + 0.587 * x[:, 1:2] + 0.114 * x[:, 2:3]).expand_as(x)
    x = torch.where((torch.rand(B, 1, 1, 1, device=dev) < p_gray), gray, x)

    # Lighting: gamma, overall brightness, white balance
    gamma = torch.exp(torch.empty(B, 1, 1, 1, device=dev).uniform_(-0.4, 0.4))
    x = x.clamp(1e-4, 1) ** gamma
    x = x * torch.empty(B, 1, 1, 1, device=dev).uniform_(0.6, 1.4)
    x = x * torch.empty(B, 3, 1, 1, device=dev).uniform_(0.85, 1.15)

    # Noise
    noisy = torch.rand(B, 1, 1, 1, device=dev) < p_noise
    x = x + noisy * torch.randn_like(x) * 0.03
    x = x.clamp(0, 1)
    return (x - mean) / std


# ------------------------------------------------------------- label shift
def shift_labels(dataset, k):
    """Label frame i with the pilot's action at frame i+k of the same demo (in memory
    only; the files are untouched). The pilot presses a key some frames after the
    image that made them decide, so k>0 pairs each image with the decision it caused.
    Clamped to the trial's trimmed range, so no idle (hover) labels leak in."""
    if k == 0:
        return
    for trial in dataset.trials:
        log, lo, hi = trial['data_log'], trial['start'], trial['end'] - 1
        actions = [e['action'] for e in log]
        trial['data_log'] = [dict(e, action=actions[min(max(i + k, lo), hi)]) for i, e in enumerate(log)]


# ------------------------------------------------------------ class weights
def class_weights(dataset, scheme):
    """Weights against the class imbalance (forward dominates). Counts include
    the mirrored copies the loader makes, since those are what training sees."""
    n = len(dataset.action_set)
    if scheme == 'none':
        return None
    counts = dataset.action_counts()
    index = dataset._action_index
    freq = np.zeros(n)
    for a, c in counts.items():
        freq[index[a]] += c / 2
        freq[index[_action_key(np.array(a) * MIRROR_ACTION)]] += c / 2
    w = np.zeros(n)
    seen = freq > 0
    w[seen] = freq[seen] ** (-0.5 if scheme == 'sqrt' else -1.0)
    w[seen] /= (w[seen] * freq[seen]).sum() / freq[seen].sum()  # average weight per sample = 1
    return torch.tensor(w, dtype=torch.float32)


# ----------------------------------------------------------------- one epoch
def cutout(x, p=0.5, max_frac=0.2):
    """Blank 1-2 random rectangles (each <= max_frac of the image area) on a fraction p of the samples:
    partial occlusion / glare. Positions are uniform, so no left/right bias."""
    B, C, H, W = x.shape
    dev = x.device
    ys = torch.arange(H, device=dev).view(1, H, 1)
    xs = torch.arange(W, device=dev).view(1, 1, W)
    for _ in range(2):
        on = torch.rand(B, device=dev) < p
        area = torch.rand(B, device=dev) * max_frac * H * W
        asp = torch.exp(torch.empty(B, device=dev).uniform_(-0.7, 0.7))
        h = (area * asp).sqrt().clamp(4, H).view(B, 1, 1)
        w = (area / asp).sqrt().clamp(4, W).view(B, 1, 1)
        cy = torch.rand(B, device=dev).view(B, 1, 1) * H
        cx = torch.rand(B, device=dev).view(B, 1, 1) * W
        m = ((ys - cy).abs() < h / 2) & ((xs - cx).abs() < w / 2) & on.view(B, 1, 1)
        fill = torch.randn(B, C, 1, 1, device=dev) * 0.5          # flat random colour (normalized space)
        x = torch.where(m.unsqueeze(1), fill.expand_as(x), x)
    return x


class TeacherEnsemble(nn.Module):
    """Averages its members' softmax probabilities; returns log-probabilities, so softmax(out / T) in distill_loss is
    the averaged distribution sharpened/softened by T. `drop`: classes zeroed and renormalized away (hover, when the
    student is trained with --no-hover-weight, as it is masked in flight anyway)."""

    def __init__(self, members, drop=None):
        super().__init__()
        self.members = nn.ModuleList(members)
        self.drop = drop or []

    def forward(self, x, s=None):
        p = torch.stack([m(x, s).float().softmax(1) for m in self.members]).mean(0)
        if self.drop:
            p = p.clone()
            p[:, self.drop] = 0.0
            p = p / p.sum(1, keepdim=True).clamp_min(1e-8)
        return p.clamp_min(1e-8).log()


def distill_loss(student_out, teacher_out, T):
    """KL(teacher || student) on temperature-softened class probabilities, scaled by T^2."""
    return F.kl_div(F.log_softmax(student_out / T, 1), F.softmax(teacher_out / T, 1), reduction='batchmean') * T * T


def run_epoch(model, loader, config, stats, device, optimizer=None, loss_fn=None, extra_aug=False,
              aug='default', aug_strength=1.0, cutout_p=0.0, teacher=None, distill_w=0.0, distill_t=2.0,
              consistency_w=0.0):
    train = optimizer is not None
    model.train(train)
    action_set = torch.tensor(stats['action_set'], dtype=torch.float32)
    n_classes = len(stats['action_set'])
    confusion = torch.zeros(n_classes, n_classes, dtype=torch.long)
    total_loss, total = 0.0, 0

    for batch in loader:
        img = batch['observation'].to(device, non_blocking=True)
        clean = img
        if train and extra_aug:
            if aug == 'robust':      # lighting, contrast, colour, local light, blur, static, lens distortion
                img = robust_gpu_aug(img, aug_strength)
            elif aug == 'robust2':   # + motion blur, hard shadows, resolution drop, colour mixing
                img = robust_gpu_aug(img, aug_strength, v2=True)
            elif aug == 'both':
                img = robust_gpu_aug(strong_photometric_aug(img), aug_strength)
            elif aug == 'both2':     # both + robust2's extras (hard shadows, motion blur, resolution drop, colour mixing)
                img = robust_gpu_aug(strong_photometric_aug(img), aug_strength, v2=True)
            else:
                img = strong_photometric_aug(img)
            if cutout_p > 0:
                img = cutout(img, cutout_p)
        state = select_state(batch['state'], config)
        state = state.to(device) if state is not None else None
        target_cls = batch['action_class'].to(device)

        with torch.set_grad_enabled(train):
            out = model(img, state)
            if config['mode'] == 'classify':
                loss = loss_fn(out, target_cls)
                if train and teacher is not None and distill_w > 0:
                    # the teacher sees the CLEAN frame, the student the augmented one: keeps the teacher's
                    # skill (e.g. mnv3_all's pole steering) and teaches the same answer under corruption
                    with torch.no_grad():
                        t_out = teacher(clean, state)
                    loss = loss + distill_w * distill_loss(out, t_out, distill_t)
                if train and consistency_w > 0:
                    with torch.no_grad():
                        c_out = model(clean, state)
                    loss = loss + consistency_w * distill_loss(out, c_out, 1.0)
            else:
                loss = F.smooth_l1_loss(out, batch['action'].to(device))

        if train:
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()

        # Accuracy over the action set, comparable between classify and regress
        with torch.no_grad():
            if config['mode'] == 'classify':
                pred = out.argmax(1).cpu()
            else:
                pred = nearest_action_class(denormalize_actions(out.float().cpu(), stats, config), action_set)
            for t, p in zip(target_cls.cpu(), pred):
                confusion[t, p] += 1

        total_loss += loss.item() * img.shape[0]
        total += img.shape[0]

    acc = confusion.diag().sum().item() / max(1, confusion.sum().item())
    per_class = confusion.diag().float() / confusion.sum(1).clamp(min=1).float()
    present = confusion.sum(1) > 0
    balanced = per_class[present].mean().item() if present.any() else 0.0
    return {'loss': total_loss / max(1, total), 'acc': acc, 'balanced_acc': balanced}, confusion


def print_confusion(confusion, action_set):
    names = [fmt_action(a) for a in action_set]
    print("\n  Validation, per demo action (rows) -> how often each was predicted:")
    for i, row in enumerate(confusion):
        n = row.sum().item()
        if n == 0:
            continue
        top = sorted(((c.item(), j) for j, c in enumerate(row) if c > 0), reverse=True)[:3]
        top_s = ", ".join(f"{names[j]} {100 * c / n:.0f}%" for c, j in top)
        print(f"    {names[i]:>22} (n={n:5d}): {top_s}")


def fmt_action(a):
    vx, vy, vz, yaw = a
    parts = []
    if vx: parts.append('fwd' if vx > 0 else 'back')
    if vy: parts.append('left' if vy > 0 else 'right')
    if vz: parts.append('up' if vz > 0 else 'down')
    if yaw: parts.append('yawL' if yaw > 0 else 'yawR')
    return '+'.join(parts) or 'hover'


def loaders_with_fixed_stats(args, stats, normalize_actions, split):
    """Like create_dataloaders, but with the crop, image size and action set of an existing
    checkpoint (for --init), so its output classes keep their meaning."""
    if split:
        train_trials, val_trials = split['train_trials'], split['val_trials']
    else:
        train_trials, val_trials = split_trials(args.data, args.val_fraction, args.seed)
    common = dict(image_size=tuple(stats['image_size']), normalize_actions=normalize_actions)
    train_ds = CrazyflieILDataset(args.data, trial_numbers=train_trials, augment=True,
                                  crop_top=stats['crop_top'], action_set=stats['action_set'], **common)
    val_ds = CrazyflieILDataset(args.data, trial_numbers=val_trials, augment=False,
                                stats=train_ds.get_stats(), **common)
    kw = dict(batch_size=args.batch_size, num_workers=args.num_workers,
              pin_memory=torch.cuda.is_available(), persistent_workers=args.num_workers > 0)
    return DataLoader(train_ds, shuffle=True, **kw), DataLoader(val_ds, shuffle=False, **kw)


# ---------------------------------------------------------------------- main
def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--data', default=str(ROOT / 'il_dataset'))
    p.add_argument('--name', default='policy', help='checkpoint name -> checkpoints/<name>.pt')
    p.add_argument('--arch', default='resnet18', choices=['resnet18', 'mobilenet_v3_small', 'mobilenet_v3_large', 'small_cnn'])
    p.add_argument('--mode', default='classify', choices=['classify', 'regress'])
    p.add_argument('--state-keys', default='', help='comma list from x,y,z,vx,vy,vz,roll,pitch,yaw (default: image only)')
    p.add_argument('--epochs', type=int, default=20)
    p.add_argument('--batch-size', type=int, default=64)
    p.add_argument('--lr', type=float, default=3e-4)
    p.add_argument('--backbone-lr-mult', type=float, default=0.3, help='lower LR for the pretrained backbone')
    p.add_argument('--weight-decay', type=float, default=1e-4)
    p.add_argument('--dropout', type=float, default=0.3)
    p.add_argument('--label-smoothing', type=float, default=0.1)
    p.add_argument('--class-weights', default='sqrt', choices=['none', 'sqrt', 'inv'])
    p.add_argument('--no-hover-weight', action='store_true',
                   help='weight 0 on the hover class (all-zero action). Hover is masked in flight and almost never in\n'
                        'the demos; its sqrt weight grows with the dataset and label smoothing then pushes EVERY frame\n'
                        'towards hover (r7: 19-37%% hover predictions). The class stays in the head, so --init works.')
    p.add_argument('--no-extra-aug', action='store_true', help='turn off the lighting/colour augmentation')
    p.add_argument('--aug', default='default', choices=['default', 'robust', 'robust2', 'both', 'both2'],
                   help='extra GPU augmentation: default = strong_photometric_aug; robust = robust_aug.py '
                        '(contrast, brightness, gamma, colour, local lighting, blur, static, lens distortion); both')
    p.add_argument('--aug-strength', type=float, default=1.0, help='scales every robust_aug range')
    p.add_argument('--distill', nargs='+', default=None,
                   help='teacher checkpoint(s) (same action set), e.g. models/mnv3_all.pt; several = their averaged '
                        'probabilities (r12). With --no-hover-weight the teacher\'s hover probability is removed too')
    p.add_argument('--distill-weight', type=float, default=1.0)
    p.add_argument('--distill-temp', type=float, default=2.0)
    p.add_argument('--consistency', type=float, default=0.0,
                   help='weight of KL(model on clean frame, detached || model on augmented frame)')
    p.add_argument('--cutout', type=float, default=0.0, help='fraction of samples with 1-2 blanked rectangles (occlusion)')
    p.add_argument('--no-pretrained', action='store_true', help='random init instead of ImageNet weights')
    p.add_argument('--select', default='balanced_acc', choices=['balanced_acc', 'acc', 'loss'],
                   help='validation metric used to keep the best checkpoint')
    p.add_argument('--label-shift', type=int, default=0,
                   help="label frame i with the action at frame i+K (K>0 = the pilot's reaction delay); "
                        "applied to train and val")
    p.add_argument('--train-all', action='store_true',
                   help='train on every trial, the val trials too (their numbers are then not held out); '
                        'saves the last epoch, so pick --epochs from a normal run')
    p.add_argument('--val-trials', type=int, nargs='*', default=None,
                   help='use exactly these trial numbers as val (instead of the random --val-fraction split)')
    p.add_argument('--exclude-trials', type=int, nargs='*', default=[],
                   help='leave these trials out of training (e.g. oversampled copies of the val trials)')
    p.add_argument('--val-fraction', type=float, default=0.2)
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--save-every', action='store_true',
                   help='also save every epoch as checkpoints/<name>_ep<k>.pt (learning curves, weight averaging)')
    p.add_argument('--num-workers', type=int, default=4)
    p.add_argument('--device', default='auto')
    p.add_argument('--init', default=None,
                   help='fine-tune from this checkpoint (e.g. models/mnv3_all.pt): keeps its arch, mode, '
                        'action set, crop and image size; use a lower --lr (1e-4) and fewer epochs')
    return p.parse_args()


def main():
    args = parse_args()
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    device = pick_device(args.device)
    print(f"Device: {device}")

    state_keys = [k.strip() for k in args.state_keys.split(',') if k.strip()]
    normalize_actions = args.mode == 'regress'
    split = {}
    if args.val_trials is not None or args.exclude_trials:
        train_trials, val_trials = split_trials(args.data, args.val_fraction, args.seed)
        every = sorted(train_trials + val_trials)
        val_trials = sorted(args.val_trials) if args.val_trials is not None else val_trials
        missing = [t for t in val_trials if t not in every]
        if missing:
            raise SystemExit(f'--val-trials {missing} not found in {args.data}')
        excl = set(args.exclude_trials) | (set() if args.train_all else set(val_trials))
        split = dict(train_trials=[t for t in every if t not in excl], val_trials=val_trials)
        print(f"{len(split['train_trials'])} train trials, val trials {val_trials}"
              + (f", excluded {sorted(args.exclude_trials)}" if args.exclude_trials else ''))
    if args.train_all:
        if not split:
            train_trials, val_trials = split_trials(args.data, args.val_fraction, args.seed)
            split = dict(train_trials=sorted(train_trials + val_trials), val_trials=val_trials)
        val_trials = split['val_trials']
        print(f"--train-all: training on all {len(split['train_trials'])} trials; "
              f"val trials {val_trials} are in training, so val numbers are NOT held out")
    init = None
    if args.init:
        init = torch.load(args.init, map_location='cpu', weights_only=False)
        ic = init['config']
        args.arch, args.mode = ic['arch'], ic['mode']
        state_keys, normalize_actions = ic['state_keys'], ic['normalize_actions']
        print(f"--init {args.init}: fine-tuning {ic['arch']} {ic['mode']} (epoch {init.get('epoch')}); "
              f"keeping its action set, crop {init['stats']['crop_top']}, image {init['stats']['image_size']}")
        train_loader, val_loader = loaders_with_fixed_stats(args, init['stats'], normalize_actions, split)
    else:
        train_loader, val_loader = create_dataloaders(
            args.data, batch_size=args.batch_size, num_workers=args.num_workers,
            normalize_actions=normalize_actions, val_fraction=args.val_fraction, seed=args.seed, **split)
    train_ds = train_loader.dataset
    if args.label_shift:
        shift_labels(train_ds, args.label_shift)
        shift_labels(val_loader.dataset, args.label_shift)
        print(f"Labels shifted by {args.label_shift} frames (train and val)")
    stats = train_ds.get_stats()
    action_set = stats['action_set']

    print("\nAction set (training counts):")
    for a, c in train_ds.action_counts().items():
        print(f"  {fmt_action(a):>22} {str(a):>28}: {c}")

    config = {
        'arch': args.arch, 'mode': args.mode, 'state_keys': state_keys,
        'n_out': len(action_set) if args.mode == 'classify' else 4,
        'normalize_actions': normalize_actions, 'dropout': args.dropout,
    }
    if init is not None:
        config = dict(init['config'], dropout=args.dropout)
        model = build_model(config, pretrained=False)
        model.load_state_dict(init['model'])
        model = model.to(device)
    else:
        model = build_model(config, pretrained=not args.no_pretrained).to(device)

    # Lower LR on the pretrained backbone, full LR on the new head
    bb_lr = args.lr * (args.backbone_lr_mult if not args.no_pretrained else 1.0)
    head_params = [p for n, p in model.named_parameters() if not n.startswith('backbone.')]
    optimizer = torch.optim.AdamW([
        {'params': model.backbone.parameters(), 'lr': bb_lr},
        {'params': head_params, 'lr': args.lr}], weight_decay=args.weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)

    weights = class_weights(train_ds, args.class_weights) if args.mode == 'classify' else None
    if args.no_hover_weight and args.mode == 'classify':
        if weights is None:
            weights = torch.ones(len(train_ds.action_set))
        for k, a in enumerate(train_ds.action_set):
            if not any(abs(v) > 1e-9 for v in a):
                weights[k] = 0.0
                print(f"Hover class {k} {a}: loss weight 0 (--no-hover-weight)")
    loss_fn = nn.CrossEntropyLoss(weight=weights.to(device) if weights is not None else None,
                                  label_smoothing=args.label_smoothing)

    teacher = None
    if args.distill:
        members = []
        for path in args.distill:
            tk = torch.load(path, map_location='cpu', weights_only=False)
            if [list(map(float, a)) for a in tk['stats']['action_set']] != [list(map(float, a)) for a in stats['action_set']]:
                raise SystemExit(f'--distill {path}: different action set')
            if tk['stats']['crop_top'] != stats['crop_top'] or list(tk['stats']['image_size']) != list(stats['image_size']):
                raise SystemExit(f'--distill {path}: different crop / image size')
            m = build_model(tk['config'], pretrained=False)
            m.load_state_dict(tk['model'])
            members.append(m)
        drop = None
        if args.no_hover_weight:
            drop = [k for k, a in enumerate(stats['action_set']) if not any(abs(v) > 1e-9 for v in a)]
        teacher = TeacherEnsemble(members, drop).to(device).eval()
        for q in teacher.parameters():
            q.requires_grad_(False)
        print(f"Distilling from {len(members)} teacher(s) {args.distill} (weight {args.distill_weight}, "
              f"T {args.distill_temp}{', hover removed from the teacher' if drop else ''})")

    out_dir = ROOT / 'checkpoints'
    out_dir.mkdir(exist_ok=True)
    ckpt_path = out_dir / f"{args.name}.pt"
    history, best, best_conf = [], None, None
    higher_better = args.select != 'loss'

    for epoch in range(1, args.epochs + 1):
        t0 = time.time()
        tr, _ = run_epoch(model, train_loader, config, stats, device, optimizer, loss_fn,
                          extra_aug=not args.no_extra_aug, aug=args.aug, aug_strength=args.aug_strength,
                          cutout_p=args.cutout, teacher=teacher, distill_w=args.distill_weight,
                          distill_t=args.distill_temp, consistency_w=args.consistency)
        va, conf = run_epoch(model, val_loader, config, stats, device, loss_fn=loss_fn)
        scheduler.step()
        history.append({'epoch': epoch, 'train': tr, 'val': va})

        score = va[args.select]
        improved = args.train_all or best is None or (score > best if higher_better else score < best)
        if improved:
            best, best_conf = score, conf
            torch.save({'model': model.state_dict(), 'stats': stats, 'config': config,
                        'epoch': epoch, 'val': va, 'args': vars(args)}, ckpt_path)
        if args.save_every:
            torch.save({'model': model.state_dict(), 'stats': stats, 'config': config,
                        'epoch': epoch, 'val': va, 'args': vars(args)}, out_dir / f"{args.name}_ep{epoch}.pt")
        print(f"epoch {epoch:3d}/{args.epochs}  "
              f"train loss {tr['loss']:.4f} acc {tr['acc']:.3f} | "
              f"val loss {va['loss']:.4f} acc {va['acc']:.3f} bal {va['balanced_acc']:.3f}  "
              f"({time.time() - t0:.0f}s){'  *saved' if improved else ''}")

        with open(out_dir / f"{args.name}_history.json", 'w') as f:
            json.dump(history, f, indent=2)

    print(f"\nBest val {args.select} = {best:.4f} -> {ckpt_path}")
    print_confusion(best_conf, action_set)


if __name__ == '__main__':
    main()
