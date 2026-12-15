"""Sideways behaviour of checkpoints in flight mode (fly_policy.PolicyRunner: action mask + EMA 0.7, same preprocessing)
on demo folders, replayed frame by frame in order. Per trial and side-to-diag setting:
  slide  = of the pilot's pure sideways frames (wall slides), % where the policy flies pure sideways the same way
  slide_side = same, but pure sideways OR the same-side diagonal
  blind  = of the pilot's forward / diagonal frames, % where the policy flies pure sideways (the blind move that hit poles)
  wrong  = of the pilot's steering frames, % where the policy steers the other way
  agree  = % of frames with exactly the pilot's move

  python ai_outputs/side_eval.py CKPT ... --data train_data/heldout_xw --out side_eval.json
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))
import argparse
import json

import cv2

from fly_policy import PolicyRunner


def kind(a):
    vx, vy = a[0], a[1]
    if abs(vy) < 1e-6:
        return 'fwd' if vx > 0 else 'none'
    return ('side' if abs(vx) < 1e-6 else 'diag') + ('L' if vy > 0 else 'R')


def run(ck, trial, s2d):
    pr = PolicyRunner(ck, device='cuda', smooth=0.7, side_to_diag=s2d)
    pr.reset()
    log = json.load(open(trial / 'data_log.json'))
    c = dict(slide=0, slide_n=0, slide_side=0, blind=0, blind_n=0, wrong=0, wrong_n=0, agree=0, n=0)
    for e in log:
        frame = cv2.imread(str(trial / e['image_path']))
        if frame.shape[0] < 480:   # demo frames are saved already cropped: pad the cropped rows back (cut off again)
            frame = cv2.copyMakeBorder(frame, 480 - frame.shape[0], 0, 0, 0, cv2.BORDER_CONSTANT)
        act, _ = pr(frame, e['state'])
        p, q = kind(e['action']), kind(act)
        if p == 'none':
            continue
        c['n'] += 1
        c['agree'] += p == q
        if p.startswith('side'):
            c['slide_n'] += 1
            c['slide'] += q == p
            c['slide_side'] += q[-1:] == p[-1]
        else:
            c['blind_n'] += 1
            c['blind'] += q.startswith('side')
        if p != 'fwd':
            c['wrong_n'] += 1
            c['wrong'] += q != 'fwd' and q[-1] != p[-1]
    pct = lambda a, b: round(100 * a / b, 1) if b else None
    return dict(slide=pct(c['slide'], c['slide_n']), slide_side=pct(c['slide_side'], c['slide_n']),
                blind=pct(c['blind'], c['blind_n']), wrong=pct(c['wrong'], c['wrong_n']),
                agree=pct(c['agree'], c['n']), slide_frames=c['slide_n'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ckpts', nargs='+')
    ap.add_argument('--data', default='train_data/heldout_xw')
    ap.add_argument('--s2d', type=float, nargs='+', default=[0.0, 0.45])
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    res = {}
    for ck in a.ckpts:
        for s in a.s2d:
            for trial in sorted((ROOT / a.data).glob('trial_*')):
                r = run(ck, trial, s)
                res.setdefault(Path(ck).stem, {}).setdefault(f's2d{s}', {})[trial.name] = r
                print(f'{Path(ck).stem:40s} s2d {s:<4} {trial.name}: {r}', flush=True)
    if a.out:
        json.dump(res, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
