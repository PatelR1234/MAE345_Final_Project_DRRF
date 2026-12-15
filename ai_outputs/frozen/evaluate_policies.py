"""
Benchmark policy checkpoints on held-out demos, clean and under demo-day perturbations.

    python ai_outputs/frozen/evaluate_policies.py checkpoints/frozen__*.pt models/r12__scr_b21t3_e12_s3.pt
    python ai_outputs/frozen/evaluate_policies.py ckpts... --sets train_data/heldout train_data/heldout_other

Takes frozen-backbone checkpoints (train_policy.py) and the repo's mobilenet checkpoints (ai_outputs/policy_model.py,
e.g. r12 as the reference). --sets = held-out trial folders, loaded with dataloader.CrazyflieILDataset rules
(same idle trimming), i.e. each checkpoint's validation data. Frames take the FLIGHT path: saved image -> the
recorded crop rows put back -> perturbation -> dataloader.preprocess_frame(frame, ckpt crop, ckpt image size).

Per checkpoint x set x condition (clean | dark | bright | hue | chswap | static, augment.PERTURB):
  loss, acc        cross-entropy (no smoothing) and argmax accuracy vs the pilot's action class
  turn_rec         of frames where the pilot turned (vy != 0 or yaw_rate != 0): % the policy turned at all
  turn_same / wrong_way   ... % it turned the same / the opposite way
  jitter           mean ||(u_t - u_{t-1}) / scale||^2 between consecutive frames of a trial (raw argmax;
                   scale = 0.2 m/s, 0.2 m/s, 0.2 m/s, 45 deg/s)
  *_flt            same after flight settings: action mask (forward / sideways / diagonals) + EMA 0.7 on the
                   probabilities, reset per trial (what fly_policy.py commands)
  net_flt          turn_same_flt - wrong_way_flt: the ranking number (as every training round since r12), since
                   wrong-way alone rewards never turning
  dist             action distribution, policy vs pilot (details.json; table for clean frames in report.md)
CPU latency: one frame, batch 1, preprocess_frame + forward, median / p95 of 30 runs, on THIS machine; flagged
when the median is over the 50 ms budget of the 20 Hz loop. (A cluster CPU is not the Mac: measure there too.)

Outputs in --out (default training_results/frozen_bench/<time>): results.csv, details.json, report.md.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent if (HERE.parent.parent / 'dataloader.py').exists() else HERE
sys.path[:0] = [str(ROOT), str(ROOT / 'ai_outputs'), str(HERE)]

import argparse
import contextlib
import csv
import io
import json
import time

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader

from dataloader import CrazyflieILDataset, preprocess_frame, recorded_crops, _action_key
from frozen_model import build_policy, flight_mask, action_name, pick_device
from augment import PERTURB

SCALE = np.array([0.2, 0.2, 0.2, 45.0], np.float32)
DEFAULT_SETS = ['train_data/heldout', 'train_data/heldout_other', 'train_data/heldout_third', 'train_data/heldout_expert']


def load_any(path, device):
    """Frozen-backbone checkpoint, or a mobilenet one from ai_outputs/policy_model.py."""
    ck = torch.load(path, map_location='cpu', weights_only=False)
    if 'backbone' in ck['config']:
        model = build_policy(ck['config'])
    else:
        from policy_model import build_model
        model = build_model(ck['config'])
    model.load_state_dict(ck['model'])
    return model.to(device).eval(), ck


def load_set(d):
    crop = max(recorded_crops(d).values())
    with contextlib.redirect_stdout(io.StringIO()):
        ds = CrazyflieILDataset(d, crop_top=crop, verbose=False)
    out = []
    for t, i in sorted(ds.samples):
        tr = ds.trials[t]
        e = tr['data_log'][i]
        out.append((str(tr['trial_dir'] / e['image_path']), tr['metadata']['crop_top'],
                    np.array(e['action'], np.float32), tr['trial_number']))
    return out


class Inputs(Dataset):
    def __init__(self, frames, cond, crop, size):
        self.frames, self.cond, self.crop, self.size = frames, cond, crop, size

    def __len__(self):
        return len(self.frames)

    def __getitem__(self, k):
        path, rec_crop, _, _ = self.frames[k]
        im = cv2.imread(path)
        if PERTURB[self.cond] is not None:
            im = PERTURB[self.cond](im, k)
        raw = np.vstack([np.zeros((rec_crop, im.shape[1], 3), np.uint8), im])
        return preprocess_frame(raw, self.crop, self.size)[0]


def direction(a):
    """-1 right, 0 straight, +1 left (vy first, else yaw)."""
    if abs(a[1]) > 1e-9:
        return int(np.sign(a[1]))
    if abs(a[3]) > 1e-9:
        return int(np.sign(a[3]))
    return 0


def turn_stats(pred, gt, sfx=''):
    turned = [k for k, g in enumerate(gt) if direction(g) != 0]
    if not turned:
        return {f'turn_rec{sfx}': float('nan'), f'turn_same{sfx}': float('nan'), f'wrong_way{sfx}': float('nan')}
    pd = np.array([direction(pred[k]) for k in turned])
    gd = np.array([direction(gt[k]) for k in turned])
    return {f'turn_rec{sfx}': 100 * float(np.mean(pd != 0)), f'turn_same{sfx}': 100 * float(np.mean(pd == gd)),
            f'wrong_way{sfx}': 100 * float(np.mean(pd == -gd))}


def jitter(u, tid):
    d = [float(np.sum(((u[k] - u[k - 1]) / SCALE) ** 2)) for k in range(1, len(u)) if tid[k] == tid[k - 1]]
    return float(np.mean(d)) if d else float('nan')


def evaluate(model, ck, X, frames, device, smooth):
    aset = np.array(ck['stats']['action_set'], np.float32)
    index = {_action_key(a): k for k, a in enumerate(aset)}
    gt = np.stack([f[2] for f in frames])
    tid = [f[3] for f in frames]
    y = torch.tensor([index.get(_action_key(a), -1) for a in gt])
    with torch.no_grad():
        logits = torch.cat([model(X[b:b + 256].to(device)).float().cpu() for b in range(0, len(X), 256)])
    ok = y >= 0
    loss = F.cross_entropy(logits[ok], y[ok]).item()
    pred = logits.argmax(1)
    u = aset[pred.numpy()]
    probs = logits.softmax(1)
    mask = flight_mask(aset).float()
    ema, uf = None, []
    for k in range(len(frames)):
        if k == 0 or tid[k] != tid[k - 1]:
            ema = None
        ema = probs[k] if ema is None else smooth * ema + (1 - smooth) * probs[k]
        uf.append(aset[int((ema * mask).argmax())])
    uf = np.stack(uf)
    m = {'loss': loss, 'acc': 100 * float((pred[ok] == y[ok]).float().mean()), 'jitter': jitter(u, tid),
         'jitter_flt': jitter(uf, tid), **turn_stats(u, gt), **turn_stats(uf, gt, '_flt')}
    m['net_flt'] = m['turn_same_flt'] - m['wrong_way_flt']
    names = [action_name(a) for a in aset]
    dist = {'policy': {n: 100 * float(np.mean(pred.numpy() == k)) for k, n in enumerate(names)},
            'policy_flt': {n: 100 * float(np.mean([np.allclose(r, aset[k]) for r in uf])) for k, n in enumerate(names)},
            'pilot': {n: 100 * float(np.mean(y.numpy() == k)) for k, n in enumerate(names)}}
    return m, dist


def cpu_latency(path, frame, runs=30):
    model, ck = load_any(path, 'cpu')
    crop, size = ck['stats']['crop_top'], tuple(ck['stats']['image_size'])
    ts = []
    with torch.no_grad():
        for r in range(runs + 3):
            t0 = time.perf_counter()
            model(preprocess_frame(frame, crop, size))
            if r >= 3:
                ts.append(1000 * (time.perf_counter() - t0))
    return float(np.median(ts)), float(np.percentile(ts, 95))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('ckpts', nargs='+')
    p.add_argument('--sets', nargs='*', default=DEFAULT_SETS)
    p.add_argument('--conditions', nargs='*', default=list(PERTURB))
    p.add_argument('--smooth', type=float, default=0.7)
    p.add_argument('--device', default='auto')
    p.add_argument('--num-workers', type=int, default=4)
    p.add_argument('--no-latency', action='store_true')
    p.add_argument('--out', default=None)
    args = p.parse_args()
    device = pick_device(args.device)
    sets = [s for s in args.sets if Path(s).exists()]
    out = Path(args.out or ROOT / 'training_results' / 'frozen_bench' / time.strftime('%Y%m%d_%H%M%S'))
    out.mkdir(parents=True, exist_ok=True)
    names = {c: Path(c).stem for c in args.ckpts}
    print(f'{len(args.ckpts)} checkpoints on {device}; sets {sets}; conditions {args.conditions}', flush=True)

    models = {c: load_any(c, device) for c in args.ckpts}
    rows, details = [], {}
    for s in sets:
        frames = load_set(s)
        for cond in args.conditions:
            groups = {}
            for c, (_, ck) in models.items():
                groups.setdefault((ck['stats']['crop_top'], tuple(ck['stats']['image_size'])), []).append(c)
            for (crop, size), cks in groups.items():
                dl = DataLoader(Inputs(frames, cond, crop, size), batch_size=256, num_workers=args.num_workers)
                X = torch.cat(list(dl))
                for c in cks:
                    m, dist = evaluate(*models[c], X, frames, device, args.smooth)
                    rows.append({'ckpt': names[c], 'set': Path(s).name, 'condition': cond, 'n': len(frames),
                                 **{k: round(v, 3) for k, v in m.items()}})
                    details[f'{names[c]}|{Path(s).name}|{cond}'] = dist
            print(f'  {Path(s).name:16s} {cond:7s} done ({len(frames)} frames)', flush=True)

    lat = {}
    if not args.no_latency:
        f0 = load_set(sets[0])[0]
        im = cv2.imread(f0[0])
        frame = np.vstack([np.zeros((f0[1], im.shape[1], 3), np.uint8), im])
        torch.set_num_threads(min(4, torch.get_num_threads()))
        for c in args.ckpts:
            lat[names[c]] = cpu_latency(c, frame)

    keys = list(rows[0].keys())
    with open(out / 'results.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    json.dump({'distributions': details, 'latency_ms': lat}, open(out / 'details.json', 'w'), indent=1)

    # report: ranking by mean net_flt over sets x conditions
    lines = [f'# Frozen-backbone benchmark ({time.strftime("%Y-%m-%d %H:%M")})', '',
             f'Sets: {", ".join(Path(s).name for s in sets)}. Conditions: {", ".join(args.conditions)}. '
             f'Flight settings: mask + EMA {args.smooth}.', '',
             '## Ranking: net correct turns (same - wrong way, flight settings), mean over sets', '']
    conds = args.conditions
    hdr = '| checkpoint | ' + ' | '.join(conds) + ' | mean all | worst drop | CPU ms (p95) |'
    lines += [hdr, '|' + '---|' * (len(conds) + 4)]
    table = []
    for c in names.values():
        per = {cd: np.mean([r['net_flt'] for r in rows if r['ckpt'] == c and r['condition'] == cd]) for cd in conds}
        mean_all = float(np.mean(list(per.values())))
        worst = min(per[cd] - per['clean'] for cd in conds if cd != 'clean') if 'clean' in per and len(conds) > 1 else float('nan')
        table.append((mean_all, c, per, worst))
    for mean_all, c, per, worst in sorted(table, reverse=True):
        l = lat.get(c)
        ls = f'{l[0]:.0f} ({l[1]:.0f}){" OVER 50" if l[0] > 50 else ""}' if l else '-'
        lines.append(f'| {c} | ' + ' | '.join(f'{per[cd]:.1f}' for cd in conds) + f' | **{mean_all:.1f}** | {worst:+.1f} | {ls} |')
    lines += ['', '## Clean frames per set', '',
              '| checkpoint | set | acc | loss | turn_rec | same | wrong | net_flt | jitter | jitter_flt |',
              '|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        if r['condition'] == 'clean':
            lines.append(f"| {r['ckpt']} | {r['set']} | {r['acc']:.1f} | {r['loss']:.3f} | {r['turn_rec']:.1f} | "
                         f"{r['turn_same']:.1f} | {r['wrong_way']:.1f} | {r['net_flt']:.1f} | {r['jitter']:.3f} | {r['jitter_flt']:.3f} |")
    lines += ['', '## Action distribution, clean frames, all sets pooled (% policy raw / flight / pilot)', '']
    for c in names.values():
        agg = {}
        for s in sets:
            d = details.get(f'{c}|{Path(s).name}|clean')
            if d:
                for kind in ('policy', 'policy_flt', 'pilot'):
                    for a, v in d[kind].items():
                        agg.setdefault(a, {}).setdefault(kind, []).append(v)
        lines.append(f'- **{c}**: ' + ', '.join(f"{a} {np.mean(v['policy']):.0f}/{np.mean(v['policy_flt']):.0f}/{np.mean(v['pilot']):.0f}"
                                                 for a, v in agg.items() if max(np.mean(x) for x in v.values()) >= 0.5))
    (out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines[:8 + len(table)]))
    print(f'\n-> {out}')


if __name__ == '__main__':
    main()
