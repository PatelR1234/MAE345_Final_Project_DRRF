"""Benchmark probability-averaging ensembles of checkpoints with evaluate_policies.py's metrics.

Each spec is a '+'-joined list of checkpoints; a spec with one checkpoint is that model alone. The ensemble's output
is log(mean softmax), so evaluate_policies' softmax / argmax / flight mask + EMA see the averaged probabilities.
All members must share action set, crop and image size (every mnv3 classify model here does).

  python ai_outputs/ensemble_eval.py models/r3__..._s0.pt+models/r8__..._s1.pt models/r8__..._s1.pt \
      --sets train_data/heldout train_data/heldout_other --out training_results/r12/ensembles
Output: results.csv (same columns as evaluate_policies.py; ckpt = the spec's short name) + details.json.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import contextlib
import csv
import io
import json
import time

import numpy as np
import torch

from fly_policy import PolicyRunner
from evaluate_policies import load_set, build_inputs, evaluate, CONDITIONS


class Ensemble(torch.nn.Module):
    def __init__(self, models):
        super().__init__()
        self.models = torch.nn.ModuleList(models)

    def forward(self, x, s=None):
        p = torch.stack([m(x, s).float().softmax(1) for m in self.models]).mean(0)
        return p.clamp_min(1e-8).log()


def short(path):
    s = Path(path).stem
    for a, b in [('_rob_ls2', ''), ('ft_comb1thr_e9', 'r8'), ('ft_comb1_e9', 'r3'), ('alldata_', 'all'),
                 ('exp2thr_both', 'x2tb'), ('r8__r8', 'r8'), ('r3__r3', 'r3')]:
        s = s.replace(a, b)
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('specs', nargs='+')
    p.add_argument('--sets', nargs='+', default=['train_data/heldout', 'train_data/heldout_other'])
    p.add_argument('--conditions', nargs='*', default=list(CONDITIONS), choices=list(CONDITIONS))
    p.add_argument('--smooth', type=float, default=0.7)
    p.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    cache = {}

    def runner(path):
        if path not in cache:
            with contextlib.redirect_stdout(io.StringIO()):
                cache[path] = PolicyRunner(path, device=a.device, smooth=a.smooth)
        return cache[path]

    pols = {}
    for spec in a.specs:
        parts = spec.split('+')
        base = runner(parts[0])
        pol = PolicyRunner.__new__(PolicyRunner)
        pol.__dict__.update(base.__dict__)
        for q in parts[1:]:
            r = runner(q)
            if r.stats['action_set'] != base.stats['action_set'] or r.crop_top != base.crop_top or r.image_size != base.image_size:
                raise SystemExit(f'{q}: different action set / crop / size from {parts[0]}')
        pol.model = Ensemble([runner(q).model for q in parts]).eval() if len(parts) > 1 else base.model
        pols['+'.join(short(q) for q in parts)] = pol

    rows, details = [], {}
    for s in a.sets:
        d = Path(s) if Path(s).is_absolute() else ROOT / s
        frames = load_set(d)
        gt = np.stack([f[2] for f in frames])
        tid = np.array([f[3] for f in frames])
        any_pol = next(iter(pols.values()))
        for cond in a.conditions:
            t0 = time.time()
            X, static = build_inputs(frames, cond, any_pol.crop_top, any_pol.image_size)
            for name, pol in pols.items():
                m, det = evaluate(pol, X, gt, tid, a.smooth, a.device)
                m.update(ckpt=name, set=d.name, condition=cond, seen='', mode='classify', frames=len(frames))
                rows.append(m)
                details[f'{name}|{d.name}|{cond}'] = det
            del X
            print(f'{d.name} {cond} ({time.time() - t0:.0f} s)', flush=True)

    keys = ['ckpt', 'set', 'condition', 'seen', 'mode', 'frames', 'loss', 'acc', 'turn_rec', 'turn_same', 'wrong_way',
            'fwd_pred', 'fwd_gt', 'turn_rec_flt', 'turn_same_flt', 'wrong_way_flt', 'jitter_flt']
    with open(out / 'results.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    (out / 'details.json').write_text(json.dumps(details))
    print(f'Saved {out}')


if __name__ == '__main__':
    main()
