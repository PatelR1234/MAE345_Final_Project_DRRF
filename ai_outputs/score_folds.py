"""Score checkpoints on held-out demos the way they fly: frames in order, EMA --smooth, flight action mask.

    python ai_outputs/score_folds.py --data <combined dir> --trials 104 109 --ckpt a.pt b.pt --json out.json

Per checkpoint (pooled over the trials; leading/trailing idle frames skipped, as in training):
  exact        policy action == pilot action
  same_side    same steering side (left / none / right)
  steer_recall of the frames where the pilot steered, share where the policy steered the same side
               (the Dec 10 failure: forward won although the box was off to one side)
  fwd_recall   of the frames where the pilot flew straight forward, share where the policy did too
  final_*      the same on the final straight only (x >= --final-x m from the trial's first frame)
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))
from fly_policy import PolicyRunner  # noqa: E402


def side(vy):
    return 1 if vy > 0.05 else -1 if vy < -0.05 else 0


def score(ckpt, data, trials, smooth, final_x):
    pol = PolicyRunner(ckpt, smooth=smooth)
    rec = {k: [] for k in ('exact', 'same', 'steer', 'fwd', 'f_same', 'f_steer')}
    per_trial = {}
    for t in trials:
        d = Path(data) / f'trial_{t:02d}'
        log = json.load(open(d / 'data_log.json'))
        crop = json.load(open(d / 'metadata.json'))['crop_top']
        moving = [i for i, e in enumerate(log) if any(v != 0 for v in e['action'])]
        x0 = log[moving[0]]['state']['x']
        pol.ema = None
        same_t = []
        for i in range(moving[0], moving[-1] + 1):
            e = log[i]
            p = Path(e['image_path'])
            img = cv2.imread(str(p if p.is_absolute() else d / p))
            raw = np.zeros((crop + img.shape[0], img.shape[1], 3), np.uint8)   # frames were saved cropped
            raw[crop:] = img
            a, _ = pol(raw, e['state'])
            pa = e['action']
            ps, qs = side(pa[1]), side(a[1])
            final = e['state']['x'] - x0 >= final_x
            rec['exact'].append(np.allclose(a, pa, atol=1e-3))
            rec['same'].append(ps == qs)
            same_t.append(ps == qs)
            if ps != 0:
                rec['steer'].append(qs == ps)
            elif pa[0] > 0.05:
                rec['fwd'].append(qs == 0 and a[0] > 0.05)
            if final:
                rec['f_same'].append(ps == qs)
                if ps != 0:
                    rec['f_steer'].append(qs == ps)
        per_trial[t] = round(float(np.mean(same_t)), 3)
    m = lambda k: round(float(np.mean(rec[k])), 4) if rec[k] else None  # noqa: E731
    return {'ckpt': str(ckpt), 'frames': len(rec['exact']), 'exact': m('exact'), 'same_side': m('same'),
            'steer_recall': m('steer'), 'fwd_recall': m('fwd'), 'final_same_side': m('f_same'),
            'final_steer_recall': m('f_steer'), 'final_steer_frames': len(rec['f_steer']),
            'per_trial_same_side': per_trial}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--data', required=True)
    p.add_argument('--trials', type=int, nargs='+', required=True)
    p.add_argument('--ckpt', nargs='+', required=True)
    p.add_argument('--smooth', type=float, default=0.7)
    p.add_argument('--final-x', type=float, default=1.6)
    p.add_argument('--json', help='append results to this JSON list')
    args = p.parse_args()
    results = []
    for c in args.ckpt:
        r = score(c, args.data, args.trials, args.smooth, args.final_x)
        r['trials'] = args.trials
        print(json.dumps(r))
        results.append(r)
    if args.json:
        path = Path(args.json)
        old = json.load(open(path)) if path.exists() else []
        json.dump(old + results, open(path, 'w'), indent=1)


if __name__ == '__main__':
    main()
