"""
Train an image-only classifier over the demos' action set.

    python ai_outputs/classifier/train.py --smoke                      # 1 epoch, a few batches: plumbing check
    python ai_outputs/classifier/train.py                              # resnet18, weighted CE, extra aug, 30 epochs
    python ai_outputs/classifier/train.py --arch mobilenet_v3_small
    python ai_outputs/classifier/train.py --loss ce                    # plain cross-entropy
    python ai_outputs/classifier/train.py --no-extra-aug               # loader augmentation only

Writes runs/<run_name>/ (repo root):
    best.pt, last.pt       {'model', 'stats', 'arch', 'num_classes', 'action_names', 'args', ...}
    log.csv                per epoch: losses, accuracy, balanced accuracy, per-class val accuracy
    curves.png, confusion.png, gradcam.png, aug_examples.png, latency.json, summary.json

Extra augmentation (train only, --no-extra-aug turns it off) runs on the GPU batch
AFTER the loader: the loader's observation is ImageNet-normalized, so the batch is
unnormalized to [0, 1], changed (brightness, contrast, gamma, strong hue,
saturation, grayscale, blur) and renormalized. It's purely photometric, so the
labels stay valid, and flight-time preprocessing (dataloader.preprocess_frame)
is unchanged: the model sees the same input pipeline as in training.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # repo root: dataloader.py, il_dataset/, runs/
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import argparse
import copy
import csv
import json
import math
import time

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.transforms.v2.functional as TF

from dataloader import (create_dataloaders, preprocess_frame, IMAGENET_MEAN, IMAGENET_STD,
                        MIRROR_ACTION, _action_key)
from models import ARCHS, build_model, action_names, pick_device


# ------------------------------------------------------------ augmentation
_RGB2YIQ = torch.tensor([[0.299, 0.587, 0.114],
                         [0.596, -0.274, -0.322],
                         [0.211, -0.523, 0.312]])
_YIQ2RGB = torch.linalg.inv(_RGB2YIQ)


def robust_photometric_aug(x, p_hue=0.8, p_gray=0.2, p_blur=0.3):
    """Per-image random lighting / colour changes on a normalized [B, 3, H, W] batch.
    Returns a normalized batch. No geometry changes, so labels stay valid."""
    B, dev = x.shape[0], x.device
    mean = torch.tensor(IMAGENET_MEAN, device=dev).view(1, 3, 1, 1)
    std = torch.tensor(IMAGENET_STD, device=dev).view(1, 3, 1, 1)
    img = (x * std + mean).clamp(0, 1)

    def U(lo, hi):
        return torch.empty(B, 1, 1, 1, device=dev).uniform_(lo, hi)

    def chance(p):
        return (torch.rand(B, 1, 1, 1, device=dev) < p).float()

    # Lighting: brightness, contrast (about each image's mean), gamma
    img = img * U(0.5, 1.5)
    m = img.mean(dim=(1, 2, 3), keepdim=True)
    img = ((img - m) * U(0.6, 1.4) + m).clamp(0, 1)
    img = img.clamp_min(1e-4) ** torch.exp(U(math.log(0.6), math.log(1.6)))

    # Colour, in YIQ: rotating (I, Q) shifts hue, scaling it changes saturation,
    # zeroing it is grayscale. Hue shifts are full-range: obstacles of any colour.
    yiq = torch.einsum('ij,bjhw->bihw', _RGB2YIQ.to(dev), img)
    theta = U(-math.pi, math.pi) * chance(p_hue)
    sat = U(0.4, 1.6) * (1 - chance(p_gray))
    cos, sin = torch.cos(theta) * sat, torch.sin(theta) * sat
    i, q = yiq[:, 1:2], yiq[:, 2:3]
    yiq = torch.cat([yiq[:, :1], cos * i - sin * q, sin * i + cos * q], 1)
    img = torch.einsum('ij,bjhw->bihw', _YIQ2RGB.to(dev), yiq).clamp(0, 1)

    # Mild blur (analog video is often soft)
    for k in torch.nonzero(torch.rand(B) < p_blur).flatten().tolist():
        s = float(torch.empty(1).uniform_(0.3, 1.5))
        img[k] = TF.gaussian_blur(img[k], kernel_size=[5, 5], sigma=[s, s])

    return (img - mean) / std


def unnormalize(x):
    mean = torch.tensor(IMAGENET_MEAN).view(3, 1, 1)
    std = torch.tensor(IMAGENET_STD).view(3, 1, 1)
    return (x.cpu() * std + mean).clamp(0, 1).permute(1, 2, 0).numpy()


# ------------------------------------------------------------ data helpers
def class_counts(ds):
    counts = ds.action_counts()
    return np.array([counts[a] for a in ds.action_set], dtype=np.float64)


def mirrored_index(action_set):
    """Index of each action's left-right mirror (the loader flips half the training samples)."""
    idx = {a: i for i, a in enumerate(action_set)}
    return np.array([idx[_action_key(np.array(a) * MIRROR_ACTION)] for a in action_set])


def class_weights(train_ds, kind):
    """Inverse-sqrt-frequency weights over the EFFECTIVE training distribution
    (half the samples are mirrored), scaled so a training sample weighs 1 on average."""
    if kind == 'ce':
        return None
    c = class_counts(train_ds)
    eff = 0.5 * (c + c[mirrored_index(train_ds.action_set)])
    w = np.where(eff > 0, 1.0 / np.sqrt(np.maximum(eff, 1e-9)), 0.0)
    w /= (w * eff).sum() / eff.sum()
    return torch.tensor(w, dtype=torch.float32)


def print_distribution(train_ds, val_ds, names):
    tc, vc = class_counts(train_ds), class_counts(val_ds)
    mirror = mirrored_index(train_ds.action_set)
    eff = 0.5 * (tc + tc[mirror])
    print(f"\n{'class':<16}{'action [vx,vy,vz,yaw]':<28}{'train':>8}{'(w/ mirror)':>12}{'val':>8}")
    for k, a in enumerate(train_ds.action_set):
        print(f"{names[k]:<16}{str(list(a)):<28}{int(tc[k]):>8}{eff[k] / eff.sum():>11.1%}"
              f"{int(vc[k]):>8}  ({vc[k] / max(vc.sum(), 1):.1%})")
    print(f"{'total':<44}{int(tc.sum()):>8}{'':>12}{int(vc.sum()):>8}\n")


# ------------------------------------------------------------ train / eval
def run_epoch(model, loader, device, loss_fn, optimizer=None, scheduler=None,
              extra_aug=False, max_batches=None, num_classes=None):
    train = optimizer is not None
    model.train(train)
    tot_loss, n = 0.0, 0
    preds, labels = [], []
    with torch.set_grad_enabled(train):
        for b, batch in enumerate(loader):
            if max_batches is not None and b >= max_batches:
                break
            x = batch['observation'].to(device, non_blocking=True)
            y = batch['action_class'].to(device, non_blocking=True)
            if train and extra_aug:
                x = robust_photometric_aug(x)
            logits = model(x)
            loss = loss_fn(logits, y)
            if train:
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                scheduler.step()
            tot_loss += loss.item() * len(y)
            n += len(y)
            preds.append(logits.argmax(1).cpu())
            labels.append(y.cpu())
    preds, labels = torch.cat(preds).numpy(), torch.cat(labels).numpy()
    return tot_loss / max(n, 1), preds, labels


def metrics(preds, labels, num_classes):
    acc = float((preds == labels).mean()) if len(labels) else float('nan')
    per_class = np.full(num_classes, np.nan)
    for k in range(num_classes):
        m = labels == k
        if m.any():
            per_class[k] = (preds[m] == k).mean()
    bal = float(np.nanmean(per_class)) if np.isfinite(per_class).any() else float('nan')
    return acc, bal, per_class


def make_scheduler(optimizer, total_steps, warmup_steps, min_frac=0.01):
    def f(step):
        if step < warmup_steps:
            return (step + 1) / warmup_steps
        p = (step - warmup_steps) / max(1, total_steps - warmup_steps)
        return min_frac + (1 - min_frac) * 0.5 * (1 + math.cos(math.pi * min(p, 1.0)))
    return torch.optim.lr_scheduler.LambdaLR(optimizer, f)


# ------------------------------------------------------------ reports
def plot_curves(rows, path):
    import matplotlib.pyplot as plt
    ep = [r['epoch'] for r in rows]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(ep, [r['train_loss'] for r in rows], 'o-', label='train (training loss)')
    ax[0].plot(ep, [r['val_loss'] for r in rows], 'o-', label='val (plain CE)')
    ax[0].set(xlabel='epoch', ylabel='loss', title='Loss')
    ax[1].plot(ep, [r['train_acc'] for r in rows], 'o-', label='train acc (augmented)')
    ax[1].plot(ep, [r['val_acc'] for r in rows], 'o-', label='val acc')
    ax[1].plot(ep, [r['val_bal_acc'] for r in rows], 'o-', label='val balanced acc')
    ax[1].set(xlabel='epoch', ylabel='accuracy', title='Accuracy', ylim=(0, 1))
    for a in ax:
        a.grid(alpha=0.3)
        a.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_confusion(preds, labels, names, path):
    import matplotlib.pyplot as plt
    K = len(names)
    cm = np.zeros((K, K), dtype=int)
    for t, p in zip(labels, preds):
        cm[t, p] += 1
    rows = cm.sum(1, keepdims=True)
    frac = np.divide(cm, rows, out=np.zeros_like(cm, dtype=float), where=rows > 0)
    fig, ax = plt.subplots(figsize=(1.0 * K + 3, 1.0 * K + 2))
    ax.imshow(frac, cmap='Blues', vmin=0, vmax=1)
    for i in range(K):
        for j in range(K):
            if cm[i, j]:
                ax.text(j, i, f"{cm[i, j]}\n{frac[i, j]:.0%}", ha='center', va='center', fontsize=8,
                        color='white' if frac[i, j] > 0.5 else 'black')
    ax.set_xticks(range(K), names, rotation=45, ha='right')
    ax.set_yticks(range(K), [f"{n} (n={rows[i, 0]})" for i, n in enumerate(names)])
    ax.set(xlabel='predicted', ylabel='pilot (true)', title='Validation confusion (row-normalized)')
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return cm


def gradcam(model, x, target):
    """Grad-CAM on the backbone's last feature map. x: [1, 3, H, W]. -> [H, W] in [0, 1]."""
    model.eval()
    with torch.enable_grad():
        logits, f = model(x, return_features=True)
        f.retain_grad()
        model.zero_grad(set_to_none=True)
        logits[0, target].backward()
        w = f.grad.mean(dim=(2, 3), keepdim=True)
        cam = F.relu((w * f).sum(1, keepdim=True))
        cam = F.interpolate(cam, size=x.shape[-2:], mode='bilinear', align_corners=False)[0, 0]
    cam = cam.detach().cpu().numpy()
    return cam / cam.max() if cam.max() > 0 else cam


def plot_gradcam(model, val_ds, device, names, path, n=12):
    import matplotlib.pyplot as plt
    labels = np.array([val_ds.action_set.index(_action_key(a)) for a in val_ds.all_actions()])
    # Round-robin over classes so rare actions (the turns) show up too
    per_class = [np.flatnonzero(labels == k) for k in range(len(names))]
    per_class = [idx[np.linspace(0, len(idx) - 1, n).astype(int)] for idx in per_class if len(idx)]
    chosen = []
    for r in range(n):
        for idx in per_class:
            if len(chosen) < n and r < len(idx) and idx[r] not in chosen:
                chosen.append(int(idx[r]))
    cols = 4
    rows = math.ceil(len(chosen) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(4.2 * cols, 2.7 * rows))
    for ax in np.atleast_1d(axes).flat:
        ax.axis('off')
    for ax, i in zip(np.atleast_1d(axes).flat, chosen):
        x = val_ds[i]['observation'].unsqueeze(0).to(device)
        with torch.no_grad():
            prob = F.softmax(model(x), 1)[0].cpu()
        pred = int(prob.argmax())
        cam = gradcam(model, x, pred)
        ax.imshow(unnormalize(x[0]))
        ax.imshow(cam, cmap='jet', alpha=0.4)
        ok = 'OK' if pred == labels[i] else 'WRONG'
        ax.set_title(f"pilot: {names[labels[i]]} | model: {names[pred]} {prob[pred]:.0%} [{ok}]", fontsize=8,
                     color='black' if pred == labels[i] else 'red')
    fig.suptitle('Grad-CAM for the predicted class (red = what drove the decision)')
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def plot_aug_examples(loader, path, n=6):
    import matplotlib.pyplot as plt
    x = next(iter(loader))['observation'][:n]
    xa = robust_photometric_aug(x.clone())
    fig, axes = plt.subplots(2, n, figsize=(2.6 * n, 3.4))
    for j in range(len(x)):
        axes[0, j].imshow(unnormalize(x[j]))
        axes[1, j].imshow(unnormalize(xa[j]))
        axes[0, j].axis('off')
        axes[1, j].axis('off')
    axes[0, 0].set_title('loader augmentation', loc='left', fontsize=9)
    axes[1, 0].set_title('+ extra robustness augmentation', loc='left', fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def raw_camera_frame(ds, k):
    """The 640x480 frame the receiver would deliver for sample k: the saved image with
    the rows it was recorded without put back (as black; they're cropped off again)."""
    t, i = ds.samples[k]
    trial = ds.trials[t]
    saved = cv2.imread(str(trial['trial_dir'] / trial['data_log'][i]['image_path']))
    return np.vstack([np.zeros((trial['metadata']['crop_top'], saved.shape[1], 3), np.uint8), saved])


def benchmark_latency(model, raw, stats, iters=200, warmup=20):
    """ms per single frame: preprocess_frame(raw 640x480) -> device -> model -> softmax -> cpu."""
    devices = ['cpu'] + (['mps'] if torch.backends.mps.is_available() else [])
    out = {}
    for d in devices:
        m = copy.deepcopy(model).to(d).eval()
        pre, total = [], []
        with torch.no_grad():
            for it in range(warmup + iters):
                t0 = time.perf_counter()
                x = preprocess_frame(raw, stats['crop_top'], tuple(stats['image_size']))
                t1 = time.perf_counter()
                p = F.softmax(m(x.to(d)), 1).cpu()   # .cpu() waits for the device
                t2 = time.perf_counter()
                if it >= warmup:
                    pre.append((t1 - t0) * 1e3)
                    total.append((t2 - t0) * 1e3)
        out[d] = {'mean_ms': float(np.mean(total)), 'p95_ms': float(np.percentile(total, 95)),
                  'preprocess_mean_ms': float(np.mean(pre)), 'iters': iters}
    return out


# ------------------------------------------------------------ main
def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--data', default=str(ROOT / 'il_dataset'))
    p.add_argument('--run-name', default=None, help='default: <arch>_<loss>_<aug>')
    p.add_argument('--runs-dir', default=str(ROOT / 'runs'))
    p.add_argument('--arch', choices=ARCHS, default='resnet18')
    p.add_argument('--no-pretrained', action='store_true')
    p.add_argument('--loss', choices=['weighted', 'ce'], default='weighted',
                   help='weighted = class-weighted CE (inverse sqrt frequency); ce = plain CE')
    p.add_argument('--label-smoothing', type=float, default=0.0)
    p.add_argument('--no-extra-aug', action='store_true', help='loader augmentation only (ablation)')
    p.add_argument('--epochs', type=int, default=30)
    p.add_argument('--batch-size', type=int, default=32)
    p.add_argument('--lr', type=float, default=1e-3, help='head learning rate')
    p.add_argument('--backbone-lr-mult', type=float, default=0.1, help='backbone LR = lr * this')
    p.add_argument('--weight-decay', type=float, default=0.01)
    p.add_argument('--warmup-epochs', type=float, default=1.0)
    p.add_argument('--val-fraction', type=float, default=0.2)
    p.add_argument('--seed', type=int, default=0, help='train/val split and init')
    p.add_argument('--num-workers', type=int, default=4)
    p.add_argument('--device', default='auto', help='auto (mps if available, else cpu), mps, cpu')
    p.add_argument('--latency-iters', type=int, default=200)
    p.add_argument('--smoke', action='store_true', help='1 epoch on a few batches, to check the plumbing')
    return p.parse_args()


def main():
    args = parse_args()
    max_train = max_val = None
    if args.smoke:
        args.epochs, max_train, max_val, args.latency_iters = 1, 5, 3, 20
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    device = pick_device(args.device)
    extra_aug = not args.no_extra_aug

    name = args.run_name or f"{args.arch}_{args.loss}_{'aug' if extra_aug else 'noaug'}" + ('_smoke' if args.smoke else '')
    run_dir = Path(args.runs_dir) / name
    k = 2
    while run_dir.exists():
        run_dir = Path(args.runs_dir) / f"{name}_{k}"
        k += 1
    run_dir.mkdir(parents=True)
    args.run_name = run_dir.name
    print(f"Run: {run_dir}\nDevice: {device} | arch {args.arch} | loss {args.loss} | extra aug {extra_aug}")

    train_loader, val_loader = create_dataloaders(args.data, batch_size=args.batch_size,
                                                  num_workers=args.num_workers,
                                                  val_fraction=args.val_fraction, seed=args.seed)
    train_ds, val_ds = train_loader.dataset, val_loader.dataset
    stats = train_ds.get_stats()
    names = action_names(train_ds.action_set)
    K = len(names)
    print_distribution(train_ds, val_ds, names)

    model = build_model(args.arch, K, pretrained=not args.no_pretrained).to(device)
    weights = class_weights(train_ds, args.loss)
    if weights is not None:
        print("Class weights:", ', '.join(f"{n} {w:.2f}" for n, w in zip(names, weights.tolist())))
    loss_fn = nn.CrossEntropyLoss(weight=None if weights is None else weights.to(device),
                                  label_smoothing=args.label_smoothing)
    val_loss_fn = nn.CrossEntropyLoss()   # plain CE on val: comparable across ablations

    head_params = [p for n, p in model.named_parameters() if not n.startswith('backbone.')]
    optimizer = torch.optim.AdamW([
        {'params': model.backbone.parameters(), 'lr': args.lr * args.backbone_lr_mult},
        {'params': head_params, 'lr': args.lr}], weight_decay=args.weight_decay)
    steps_per_epoch = min(len(train_loader), max_train or len(train_loader))
    scheduler = make_scheduler(optimizer, args.epochs * steps_per_epoch,
                               max(1, int(args.warmup_epochs * steps_per_epoch)))

    if extra_aug:
        plot_aug_examples(train_loader, run_dir / 'aug_examples.png')

    def checkpoint(epoch, acc, bal):
        return {'model': model.state_dict(), 'stats': stats, 'arch': args.arch, 'num_classes': K,
                'action_names': names, 'args': vars(args), 'epoch': epoch, 'val_acc': acc,
                'val_bal_acc': bal, 'train_trials': [t['trial_number'] for t in train_ds.trials],
                'val_trials': [t['trial_number'] for t in val_ds.trials]}

    rows, best = [], None
    csv_path = run_dir / 'log.csv'
    fields = ['epoch', 'lr_head', 'train_loss', 'train_acc', 'val_loss', 'val_acc', 'val_bal_acc', 'secs'] + \
             [f"val_acc_{n}" for n in names]
    with open(csv_path, 'w', newline='') as f:
        csv.writer(f).writerow(fields)

    for epoch in range(1, args.epochs + 1):
        t0 = time.time()
        lr_head = optimizer.param_groups[1]['lr']
        tr_loss, tr_p, tr_y = run_epoch(model, train_loader, device, loss_fn, optimizer, scheduler,
                                        extra_aug, max_train)
        va_loss, va_p, va_y = run_epoch(model, val_loader, device, val_loss_fn, max_batches=max_val)
        tr_acc = float((tr_p == tr_y).mean())
        va_acc, va_bal, per_class = metrics(va_p, va_y, K)
        secs = time.time() - t0
        row = {'epoch': epoch, 'lr_head': lr_head, 'train_loss': tr_loss, 'train_acc': tr_acc,
               'val_loss': va_loss, 'val_acc': va_acc, 'val_bal_acc': va_bal, 'secs': secs}
        rows.append(row)
        with open(csv_path, 'a', newline='') as f:
            csv.writer(f).writerow([row[k] for k in fields[:8]] +
                                   ['' if np.isnan(a) else a for a in per_class])

        is_best = best is None or va_acc > best['val_acc']
        print(f"epoch {epoch:2d}/{args.epochs}  train loss {tr_loss:.3f} acc {tr_acc:.3f} | "
              f"val loss {va_loss:.3f} acc {va_acc:.3f} bal {va_bal:.3f} | {secs:.0f}s"
              + ("  * best" if is_best else ""))
        print("   per-class val acc: " + ', '.join(
            f"{n} {'-' if np.isnan(a) else f'{a:.2f}'}" for n, a in zip(names, per_class)), flush=True)
        ck = checkpoint(epoch, va_acc, va_bal)
        torch.save(ck, run_dir / 'last.pt')
        if is_best:
            best = {'epoch': epoch, 'val_acc': va_acc, 'val_bal_acc': va_bal}
            torch.save(ck, run_dir / 'best.pt')

    # ---------------- reports on the best checkpoint
    print(f"\nBest epoch {best['epoch']}: val acc {best['val_acc']:.3f}, balanced {best['val_bal_acc']:.3f}. Reports...")
    ck = torch.load(run_dir / 'best.pt', map_location='cpu', weights_only=True)
    model.load_state_dict(ck['model'])
    model.eval()
    plot_curves(rows, run_dir / 'curves.png')
    _, va_p, va_y = run_epoch(model, val_loader, device, val_loss_fn, max_batches=max_val)
    va_acc, va_bal, per_class = metrics(va_p, va_y, K)
    cm = plot_confusion(va_p, va_y, names, run_dir / 'confusion.png')
    plot_gradcam(model, val_ds, device, names, run_dir / 'gradcam.png')
    latency = benchmark_latency(model.cpu(), raw_camera_frame(val_ds, 0), stats, iters=args.latency_iters)
    (run_dir / 'latency.json').write_text(json.dumps(latency, indent=2))

    pred_frac = np.bincount(va_p, minlength=K) / max(len(va_p), 1)
    true_frac = np.bincount(va_y, minlength=K) / max(len(va_y), 1)
    summary = {'run': run_dir.name, 'best_epoch': best['epoch'], 'val_acc': va_acc, 'val_bal_acc': va_bal,
               'per_class_val_acc': {n: (None if np.isnan(a) else float(a)) for n, a in zip(names, per_class)},
               'val_pred_fraction': dict(zip(names, pred_frac.round(4).tolist())),
               'val_true_fraction': dict(zip(names, true_frac.round(4).tolist())),
               'confusion': cm.tolist(), 'action_names': names, 'latency': latency, 'args': vars(args)}
    (run_dir / 'summary.json').write_text(json.dumps(summary, indent=2))

    print(f"\n{'class':<14}{'val n':>7}{'acc':>7}{'true %':>8}{'pred %':>8}")
    for k in range(K):
        a = per_class[k]
        print(f"{names[k]:<14}{int(cm[k].sum()):>7}{'-' if np.isnan(a) else f'{a:.2f}':>7}"
              f"{true_frac[k]:>8.1%}{pred_frac[k]:>8.1%}")
    for d, r in latency.items():
        print(f"Latency {d}: mean {r['mean_ms']:.1f} ms, p95 {r['p95_ms']:.1f} ms "
              f"(preprocess_frame {r['preprocess_mean_ms']:.1f} ms)")
    print(f"\nDone: {run_dir}")


if __name__ == '__main__':
    main()
