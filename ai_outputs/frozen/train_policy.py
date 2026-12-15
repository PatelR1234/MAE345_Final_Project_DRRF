"""
Train a frozen-backbone imitation policy (DINOv2 ViT-S/14 or Depth Anything V2 Small) on the IL demos.

    python ai_outputs/frozen/train_policy.py --backbone dinov2
    python ai_outputs/frozen/train_policy.py --backbone depth_anything_v2 --seeds 0 1 2 3
    python ai_outputs/frozen/train_policy.py --backbone dinov2 --data il_dataset --val-sets ''   # staff demos only

Data (dataloader.py): --data = training trial folders (default train_data/b21t3 = r12's mix: staff + own x2 +
expert + third room x3; merged logs point at the images in il_dataset/, imitation_data/, third_team_data/).
--val-sets = held-out folders (own demos 8 19 30 41, other team, third room, expert cases). Every trial in
--data trains (like r12's --train-all); the val sets are monitored each epoch and benchmarked afterwards by
evaluate_policies.py. The action set covers train + val actions, so validation never meets an unknown class.

How (models in frozen_model.py): the backbone is frozen, so its 3x4 cell features are computed ONCE per unique
image for --views views and cached in --cache: view 0 clean, 1 mirrored, then pairs (augmented, mirrored +
augmented), augmented = augment.train_aug (geometry, lighting, gamma, hue, channel swaps, 5.8 GHz static). Each
epoch picks one random view per sample (mirrored views take the mirrored label: vy, yaw_rate negated) and trains
only PooledProjection.proj + the MLP head: seconds per epoch. Loss as r12: cross-entropy, label smoothing 0.2,
sqrt inverse-frequency class weights, hover weight 0 (hover is masked in flight).

Output: checkpoints/frozen__<backbone>_<data>_s<seed>.pt, saved on CPU:
  {'model': model.cpu().state_dict(), 'stats': train_dataset.get_stats(), 'config': {...}, 'epoch', 'history', 'args'}
Loads on macOS with torch.load(path, map_location='cpu') (frozen_model.load_checkpoint).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent if (HERE.parent.parent / 'dataloader.py').exists() else HERE   # repo, or a flat copy
sys.path[:0] = [str(ROOT), str(HERE)]

import argparse
import contextlib
import io
import json
import math
import time

import cv2
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

from dataloader import (CrazyflieILDataset, _image_transform, _action_key, build_action_set, recorded_crops,
                        MIRROR_ACTION)
from frozen_model import FrozenPolicy, BACKBONES, is_hover, pick_device
from augment import train_aug

DEFAULT_VAL = ['train_data/heldout', 'train_data/heldout_other', 'train_data/heldout_third', 'train_data/heldout_expert']


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


def make_datasets(data, val_sets):
    """Training dataset (its get_stats() is saved with the model) + val datasets with those stats."""
    crop = max(max(recorded_crops(d).values()) for d in [data] + val_sets)
    acts = [quiet(CrazyflieILDataset, d, crop_top=crop, verbose=False).all_actions() for d in [data] + val_sets]
    action_set = build_action_set(np.concatenate(acts))
    train_ds = quiet(CrazyflieILDataset, data, crop_top=crop, augment=True, action_set=action_set, verbose=False)
    stats = train_ds.get_stats()
    vals = {Path(d).name: quiet(CrazyflieILDataset, d, stats=stats, verbose=False) for d in val_sets}
    return train_ds, stats, vals


def unique_images(ds):
    """Unique (image path, extra crop) and one uid per sample (repeated trial copies share their images)."""
    keys, index, uid = [], {}, []
    for t, i in ds.samples:
        tr = ds.trials[t]
        k = (str((tr['trial_dir'] / tr['data_log'][i]['image_path']).resolve()), tr['extra_crop'])
        if k not in index:
            index[k] = len(keys)
            keys.append(k)
        uid.append(index[k])
    return keys, torch.tensor(uid)


def labels(ds):
    cls, mcls = [], []
    for t, i in ds.samples:
        a = np.array(ds.trials[t]['data_log'][i]['action'], np.float32)
        cls.append(ds._action_index[_action_key(a)])
        mcls.append(ds._action_index[_action_key(a * MIRROR_ACTION)])
    return torch.tensor(cls), torch.tensor(mcls)


class Frames(Dataset):
    """Unique images through the dataset's own non-augmented transform (same pixels as CrazyflieILDataset)."""

    def __init__(self, keys, image_size):
        self.keys, self.tf = keys, _image_transform(tuple(image_size), False)

    def __len__(self):
        return len(self.keys)

    def __getitem__(self, k):
        path, extra = self.keys[k]
        im = cv2.imread(path)
        if im is None:
            raise ValueError(f'cannot read {path}')
        return self.tf(cv2.cvtColor(im[extra:], cv2.COLOR_BGR2RGB))


@torch.no_grad()
def cache_cells(model, ds, stats, views, path, device, workers, fp16):
    keys, uid = unique_images(ds)
    if path.exists():
        c = torch.load(path, weights_only=False)
        if c['keys'] == keys and c['views'] == views:
            print(f'  cache hit {path.name}')
            return c['cells'], uid
    print(f'  caching {len(keys)} unique images x {views} views -> {path.name}', flush=True)
    gen = torch.Generator().manual_seed(1234)
    torch.manual_seed(1234)
    cells = torch.empty(len(keys), views, model.backbone.out_ch, 3, 4, dtype=torch.float16)
    loader = DataLoader(Frames(keys, stats['image_size']), batch_size=128, num_workers=workers,
                        pin_memory=device.type == 'cuda')
    n, t0 = 0, time.time()
    amp = torch.autocast('cuda', dtype=torch.float16) if (fp16 and device.type == 'cuda') else contextlib.nullcontext()
    for x in loader:
        x = x.to(device, non_blocking=True)
        vs = [x, x.flip(-1)]
        while len(vs) < views:
            vs += [train_aug(x, gen=gen), train_aug(x.flip(-1), gen=gen)]
        for v in range(views):
            with amp:
                cells[n:n + len(x), v] = model.cells(vs[v]).half().cpu()
        n += len(x)
        if (n // 128) % 25 == 0 or n == len(keys):
            print(f'    {n}/{len(keys)}  {time.time() - t0:.0f}s', flush=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({'cells': cells, 'keys': keys, 'views': views}, path)
    return cells, uid


def class_weights(ds):
    """sqrt inverse frequency over the training classes incl. mirrored copies (as ai_outputs/train.py), hover 0."""
    n = len(ds.action_set)
    freq = np.zeros(n)
    for a, c in ds.action_counts().items():
        freq[ds._action_index[a]] += c / 2
        freq[ds._action_index[_action_key(np.array(a) * MIRROR_ACTION)]] += c / 2
    w = np.zeros(n)
    seen = freq > 0
    w[seen] = freq[seen] ** -0.5
    w[seen] /= (w[seen] * freq[seen]).sum() / freq[seen].sum()
    for k, a in enumerate(ds.action_set):
        if is_hover(a):
            w[k] = 0.0
    return torch.tensor(w, dtype=torch.float32)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--backbone', required=True, choices=BACKBONES)
    p.add_argument('--data', default='train_data/b21t3')
    p.add_argument('--val-sets', nargs='*', default=DEFAULT_VAL)
    p.add_argument('--views', type=int, default=6, help='cached views per image: 2 clean (+mirror) + augmented pairs')
    p.add_argument('--seeds', type=int, nargs='+', default=[0, 1])
    p.add_argument('--epochs', type=int, default=30)
    p.add_argument('--batch-size', type=int, default=256)
    p.add_argument('--lr', type=float, default=1e-3)
    p.add_argument('--weight-decay', type=float, default=1e-2)
    p.add_argument('--dropout', type=float, default=0.3)
    p.add_argument('--label-smoothing', type=float, default=0.2)
    p.add_argument('--cache', default=str(ROOT / 'checkpoints' / 'frozen_cache'))
    p.add_argument('--out', default=str(ROOT / 'checkpoints'))
    p.add_argument('--num-workers', type=int, default=4)
    p.add_argument('--no-fp16', action='store_true', help='fp32 backbone while caching (default fp16 autocast on CUDA)')
    p.add_argument('--device', default='auto')
    args = p.parse_args()
    args.val_sets = [v for v in args.val_sets if v and Path(v).exists()]

    device = pick_device(args.device)
    t_start = time.time()
    train_ds, stats, vals = make_datasets(args.data, args.val_sets)
    print(f'Device {device} | {args.backbone} | train {args.data}: {len(train_ds.trials)} trials, {len(train_ds)} '
          f'samples | val {[f"{k} ({len(v)})" for k, v in vals.items()]} | crop {stats["crop_top"]} | '
          f'{len(stats["action_set"])} classes', flush=True)

    base = FrozenPolicy(args.backbone, len(stats['action_set']), args.dropout, pretrained=True).to(device)
    cache = Path(args.cache)
    cells, uid = cache_cells(base, train_ds, stats, args.views, cache / f'{args.backbone}_{Path(args.data).name}_v{args.views}.pt',
                             device, args.num_workers, not args.no_fp16)
    mon = {}
    for k, ds in vals.items():
        c, u = cache_cells(base, ds, stats, 1, cache / f'{args.backbone}_{k}_v1.pt', device, args.num_workers, not args.no_fp16)
        mon[k] = (c.to(device), u.to(device), labels(ds)[0])
    print(f'features ready in {time.time() - t_start:.0f}s', flush=True)

    cells = cells.to(device)
    uid = uid.to(device)
    cls, mcls = (t.to(device) for t in labels(train_ds))
    loss_fn = nn.CrossEntropyLoss(weight=class_weights(train_ds).to(device), label_smoothing=args.label_smoothing)
    head_state = {k: v.clone() for k, v in base.state_dict().items() if not k.startswith('backbone.')}
    config = {'arch': f'frozen_{args.backbone}', 'backbone': args.backbone, 'mode': 'classify', 'state_keys': [],
              'n_out': len(stats['action_set']), 'normalize_actions': False, 'dropout': args.dropout,
              'grid': [3, 4], 'pad_to_multiple': 14}
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    for seed in args.seeds:
        torch.manual_seed(seed)
        model = base
        for m in list(model.pool.proj.modules()) + list(model.head.modules()):   # fresh head per seed
            if hasattr(m, 'reset_parameters'):
                m.reset_parameters()
        params = list(model.pool.proj.parameters()) + list(model.head.parameters())
        opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=args.weight_decay)
        steps = args.epochs * math.ceil(len(uid) / args.batch_size)
        warm = max(1, steps // 10)       # linear warmup 10%, then cosine to 0
        sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / warm) * 0.5 *
                                                  (1 + math.cos(math.pi * min(1.0, s / max(1, steps)))))
        name = f'frozen__{args.backbone}_{Path(args.data).name}_s{seed}'
        hist = []
        for ep in range(1, args.epochs + 1):
            model.train()
            perm = torch.randperm(len(uid), device=device)
            tl = tc = tn = 0
            for b in range(0, len(perm), args.batch_size):
                j = perm[b:b + args.batch_size]
                v = torch.randint(0, args.views, (len(j),), device=device)
                y = torch.where(v % 2 == 1, mcls[j], cls[j])
                out = model.forward_cells(cells[uid[j], v].float())
                loss = loss_fn(out, y)
                opt.zero_grad(set_to_none=True)
                loss.backward()
                opt.step()
                sched.step()
                tl += loss.item() * len(j)
                tc += (out.argmax(1) == y).sum().item()
                tn += len(j)
            rec = {'epoch': ep, 'train_loss': round(tl / tn, 4), 'train_acc': round(tc / tn, 4)}
            model.eval()
            with torch.no_grad():
                for k, (c, u, y) in mon.items():
                    pr = torch.cat([model.forward_cells(c[u[b:b + 2048], 0].float()).argmax(1).cpu()
                                    for b in range(0, len(u), 2048)])
                    rec[f'{k}_acc'] = round((pr == y).float().mean().item(), 4)
                    rec[f'{k}_bal'] = round(float(np.mean([(pr[y == q] == q).float().mean().item()
                                                           for q in y.unique().tolist()])), 4)
            hist.append(rec)
            if ep == 1 or ep % 5 == 0 or ep == args.epochs:
                print(f'{name} ep {ep:2d}  ' + '  '.join(f'{k} {v}' for k, v in rec.items() if k != 'epoch'), flush=True)
        path = out_dir / f'{name}.pt'
        torch.save({'model': {k: v.detach().cpu() for k, v in model.state_dict().items()}, 'stats': stats,
                    'config': config, 'epoch': args.epochs, 'history': hist,
                    'args': dict(vars(args), seed=seed, train_all=True)}, path)
        json.dump(hist, open(out_dir / f'{name}_history.json', 'w'), indent=1)
        print(f'-> {path}', flush=True)
        model.load_state_dict({**model.state_dict(), **head_state})
    print(f'done in {time.time() - t_start:.0f}s')


if __name__ == '__main__':
    main()
