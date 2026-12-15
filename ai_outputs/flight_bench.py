"""Offline benchmark with the EXACT flight decision rule (Dec 15 2026).

Runs fly_policy.PolicyRunner's own __call__ (action mask, EMA, side-to-diag, hysteresis) frame by frame over held-out
demos, so the options the real flights use are included (evaluate_policies / ensemble_eval only model mask + EMA).
Network outputs are computed once per checkpoint / set / condition in GPU batches; the runner then replays them.

Per set and setting (EMA reset at each trial start):
  net    = same - wrong over the pilot's steering frames (same / opposite side as the pilot, vy sign)
  blind  = of the pilot's forward / diagonal frames, % where the policy flies PURE sideways (the move that hit poles)
  slide  = of the pilot's pure sideways frames, % where the policy goes to the same side (pure or diagonal)
  side   = % of all frames the policy flies pure sideways;  flips = L<->R switches per 100 frames

  python ai_outputs/flight_bench.py models/l7__r12_ft_e3.pt ... --settings 0:0.1 0.45:0.1 --out training_results/x/fb
Settings are s2d:hysteresis. Output: results.csv + a printed table.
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

import numpy as np
import torch

import fly_policy
from fly_policy import PolicyRunner
from evaluate_policies import load_set, build_inputs, CONDITIONS


class Replay(torch.nn.Module):
    """Stands in for the network inside PolicyRunner: returns the next precomputed output."""
    def __init__(self):
        super().__init__()
        self.out, self.k = None, 0

    def forward(self, x, s=None):
        o = self.out[self.k:self.k + 1]
        self.k += 1
        return o


def side(a):
    return 0 if abs(a[1]) < 1e-6 else (1 if a[1] > 0 else -1)


def pure_side(a):
    return abs(a[0]) < 1e-6 and abs(a[1]) > 1e-6


def score(pr, out, frames):
    pr.model = Replay()
    pr.model.out = out
    tids = [f[3] for f in frames]
    c = dict(st=0, same=0, wrong=0, mv=0, blind=0, sl=0, slide=0, side=0, flips=0, n=0)
    prev = None
    for k, f in enumerate(frames):
        if k == 0 or tids[k] != tids[k - 1]:
            pr.reset()
            prev = None
        pr.model.k = k
        act, _ = pr(None, {})
        act = act.tolist() if hasattr(act, 'tolist') else list(act)
        g = f[2]
        if abs(g[0]) < 1e-6 and abs(g[1]) < 1e-6:
            continue                                         # pilot idle / yaw only
        c['n'] += 1
        ps, gs = side(act), side(g)
        if gs:
            c['st'] += 1
            c['same'] += ps == gs
            c['wrong'] += ps == -gs
        if pure_side(g):
            c['sl'] += 1
            c['slide'] += ps == gs
        else:
            c['mv'] += 1
            c['blind'] += pure_side(act)
        c['side'] += pure_side(act)
        if ps and prev and ps == -prev:
            c['flips'] += 1
        if ps:
            prev = ps
    pct = lambda a, b: 100.0 * a / b if b else float('nan')
    return dict(net=pct(c['same'] - c['wrong'], c['st']), same=pct(c['same'], c['st']), wrong=pct(c['wrong'], c['st']),
                blind=pct(c['blind'], c['mv']), slide=pct(c['slide'], c['sl']), side=pct(c['side'], c['n']),
                flips=pct(c['flips'], c['n']), frames=c['n'])


def load_flights():
    """Logged real flights with frames (flight_logs/run_*/images): no pilot labels. Each frame gets want = the vy
    sign toward the box on the final straight (x >= 1.6 m) of a miss with a known side (as replay_flights.py),
    else 0. Returns (frames as (None, None, action=0, run index), want array, X inputs builder)."""
    import json
    import cv2
    from dataloader import preprocess_frame
    notes = json.load(open(ROOT / 'flight_logs' / 'notes.json'))
    frames, wants, raws = [], [], []
    for ri, run in enumerate(sorted((ROOT / 'flight_logs').glob('run_*'))):
        res = notes.get(run.name, {}).get('result', '')
        if not (run / 'images').exists() or 'INVALID' in res or 'no takeoff' in res:
            continue
        want = -1 if 'left' in res else (1 if 'right' in res else 0)
        log = json.load(open(run / 'data_log.json'))
        crop = json.load(open(run / 'metadata.json'))['crop_top']
        x0 = log[0]['state']['x']
        for e in log:
            img = cv2.imread(str(run / e['image_path']))
            if img is None:
                continue
            raws.append((img, crop))
            frames.append((None, crop, np.zeros(4, np.float32), ri))
            wants.append(want if e['state']['x'] - x0 >= 1.6 else 0)
    return frames, np.array(wants), raws


def flight_inputs(raws, crop_top, size):
    from dataloader import preprocess_frame
    X = []
    for img, crop in raws:
        raw = np.zeros((crop + img.shape[0], img.shape[1], 3), np.uint8)
        raw[crop:] = img
        X.append(preprocess_frame(raw, crop_top, size)[0].half())
    return torch.stack(X)


def score_flights(pr, out, frames, wants):
    pr.model = Replay()
    pr.model.out = out
    c = dict(n=0, side=0, flips=0, fs=0, tow=0, away=0)
    prev = None
    for k, f in enumerate(frames):
        if k == 0 or f[3] != frames[k - 1][3]:
            pr.reset()
            prev = None
        pr.model.k = k
        act, _ = pr(None, {})
        act = act.tolist() if hasattr(act, 'tolist') else list(act)
        ps = side(act)
        c['n'] += 1
        c['side'] += pure_side(act)
        if ps and prev and ps == -prev:
            c['flips'] += 1
        if ps:
            prev = ps
        if wants[k]:
            c['fs'] += 1
            c['tow'] += ps == wants[k]
            c['away'] += ps == -wants[k]
    pct = lambda a, b: 100.0 * a / b if b else float('nan')
    return dict(net=pct(c['tow'] - c['away'], c['fs']), same=pct(c['tow'], c['fs']), wrong=pct(c['away'], c['fs']),
                blind=pct(c['side'], c['n']), slide=float('nan'), side=pct(c['side'], c['n']),
                flips=pct(c['flips'], c['n']), frames=c['n'])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('ckpts', nargs='+')
    p.add_argument('--sets', nargs='+', default=['train_data/heldout_other', 'train_data/heldout_xw'])
    p.add_argument('--conditions', nargs='+', default=['clean', 'dark', 'hue'], choices=list(CONDITIONS))
    p.add_argument('--settings', nargs='+', default=['0:0.1', '0.45:0.1'])
    p.add_argument('--smooth', type=float, default=0.7)
    p.add_argument('--flights', action='store_true',
                   help='also replay the logged real flights with frames (set "flights": net = toward - away box '
                        'on the final straight of known-side misses; side / flips = blind sideways, L/R flips)')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    fly_policy.preprocess_frame = lambda f, c, s: torch.zeros(1)   # the Replay model ignores its input
    settings = [tuple(float(v) for v in s.split(':')) for s in a.settings]
    with contextlib.redirect_stdout(io.StringIO()):
        nets = {ck: PolicyRunner(ck, device=dev) for ck in a.ckpts}
    first = next(iter(nets.values()))
    crop, size = first.crop_top, first.image_size
    rows = []
    if a.flights:
        frames, wants, raws = load_flights()
        X = flight_inputs(raws, crop, size)
        del raws
        for ck, net in nets.items():
            with torch.no_grad():
                out = torch.cat([net.model(X[b:b + 256].to(dev).float(), None).float().cpu()
                                 for b in range(0, len(X), 256)])
            for s2d, hy in settings:
                with contextlib.redirect_stdout(io.StringIO()):
                    pr = PolicyRunner(ck, device='cpu', smooth=a.smooth, side_to_diag=s2d, hysteresis=hy)
                r = score_flights(pr, out, frames, wants)
                rows.append(dict(ckpt=Path(ck).stem, set='flights', condition='real', s2d=s2d, hyst=hy, **r))
        del X
        print(f'done flights ({len(frames)} frames)', flush=True)
    for s in a.sets:
        frames = load_set(ROOT / s)
        for cond in a.conditions:
            X, _ = build_inputs(frames, cond, crop, size)
            for ck, net in nets.items():
                outs = []
                with torch.no_grad():
                    for b in range(0, len(X), 256):
                        outs.append(net.model(X[b:b + 256].to(dev).float(), None).float().cpu())
                out = torch.cat(outs)
                for s2d, hy in settings:
                    with contextlib.redirect_stdout(io.StringIO()):
                        pr = PolicyRunner(ck, device='cpu', smooth=a.smooth, side_to_diag=s2d, hysteresis=hy)
                    r = score(pr, out, frames)
                    rows.append(dict(ckpt=Path(ck).stem, set=Path(s).name, condition=cond, s2d=s2d, hyst=hy, **r))
            del X
            print(f'done {s} {cond}', flush=True)
    outd = ROOT / a.out
    outd.mkdir(parents=True, exist_ok=True)
    with open(outd / 'results.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    # summary: mean over conditions, per set
    keys = sorted({(r['ckpt'], r['s2d'], r['hyst']) for r in rows}, key=lambda k: (k[0], k[1]))
    sets = (['flights'] if a.flights else []) + [Path(s).name for s in a.sets]
    head = lambda s: (f'{s} box net / side / flips' if s == 'flights' else f'{s} net / wrong / blind / slide')
    lines = ['| model | s2d | ' + ' | '.join(head(s) for s in sets) + ' |',
             '|---|---|' + '---|' * len(sets)]
    for ck, s2d, hy in keys:
        cells = []
        for s in sets:
            rr = [r for r in rows if r['ckpt'] == ck and r['set'] == s and r['s2d'] == s2d and r['hyst'] == hy]
            m = {k: np.nanmean([r[k] for r in rr]) for k in ('net', 'wrong', 'blind', 'slide', 'side', 'flips')}
            if s == 'flights':
                cells.append(f"{m['net']:.1f} / {m['side']:.1f} / {m['flips']:.1f}")
            else:
                cells.append(f"{m['net']:.1f} / {m['wrong']:.1f} / {m['blind']:.1f} / {m['slide']:.1f}")
        lines.append(f'| {ck} | {s2d:g} | ' + ' | '.join(cells) + ' |')
    txt = '\n'.join(lines)
    (outd / 'table.md').write_text(txt + '\n')
    print(txt)


if __name__ == '__main__':
    main()
