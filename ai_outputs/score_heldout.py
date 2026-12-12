"""Score checkpoints on the held-out own demos, through the same path as flight.

    python ai_outputs/score_heldout.py models/mnv3_all.pt checkpoints/comb_3_s0.pt
    python ai_outputs/score_heldout.py checkpoints/*.pt --csv training_results/scores_m3mac.csv

Held-out demos come from merge_demos.py (default train_data/heldout/: own trials 8 19 30 41 as
trial_1XX, cleaned the same way as the training demos). Every frame goes through fly_policy's
PolicyRunner with the flight settings (action mask: forward / sideways / diagonals; --smooth 0.7),
so the numbers describe what would be flown.

Columns (percent of frames):
  exact         policy action == pilot action
  side          same steering side (left / straight / right) as the pilot
  side_poles    same, while x - x_start < --final-x (the pole section)
  side_final    same, on the final straight (x - x_start >= --final-x, default 1.6 m)
  steer_final   on the final straight, of the frames where the PILOT steered, how often the policy
                steered the same way. Today's flights failed exactly here (flew straight past the box),
                and "side" alone hides it because flying straight is right most of the time.
  score         (side + steer_final) / 2: what training_queue.py ranks recipes by.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import csv
import time

import cv2
import numpy as np

from dataloader import CrazyflieILDataset  # noqa: E402
from fly_policy import PolicyRunner  # noqa: E402
from policy_model import nearest_action_class  # noqa: E402
import torch  # noqa: E402

FIELDS = ['ckpt', 'exact', 'side', 'side_poles', 'side_final', 'steer_final', 'score', 'frames',
          'final_frames', 'final_pilot_steer_frames', 'trials', 'smooth', 'scored_at']


def side(vy):
    return 0 if abs(vy) < 1e-6 else (1 if vy > 0 else -1)


def score(ckpt, data, smooth, final_x, trials=None, device='cpu'):
    policy = PolicyRunner(ckpt, device=device, smooth=smooth, allow=())
    if trials is None:
        trials = sorted(int(d.name.split('_')[1]) for d in Path(data).iterdir()
                        if d.is_dir() and d.name.startswith('trial_'))
    c = dict(n=0, exact=0, side=0, pn=0, pside=0, fn=0, fside=0, sn=0, ssteer=0)
    for n in trials:
        ds = CrazyflieILDataset(data, trial_numbers=[n], stats=policy.stats, verbose=False)
        trial = ds.trials[0]
        crop = trial['metadata']['crop_top']
        log = trial['data_log']
        x0 = log[ds.samples[0][1]]['state']['x']
        policy.ema = None
        for _, i in ds.samples:
            e = log[i]
            saved = cv2.imread(str(trial['trial_dir'] / e['image_path']))
            raw = np.vstack([np.zeros((crop, saved.shape[1], 3), np.uint8), saved])
            pred, _ = policy(raw, e['state'])
            if policy.config['mode'] == 'regress':   # snap to the demo action set, as evaluate.py does
                k = int(nearest_action_class(torch.tensor([pred], dtype=torch.float32), policy.action_set)[0])
                pred = policy.action_set[k].tolist()
            demo = e['action']
            same = side(pred[1]) == side(demo[1])
            c['n'] += 1
            c['exact'] += int(np.allclose(pred, demo, atol=1e-3))
            c['side'] += same
            if e['state']['x'] - x0 >= final_x:
                c['fn'] += 1
                c['fside'] += same
                if side(demo[1]) != 0:
                    c['sn'] += 1
                    c['ssteer'] += same
            else:
                c['pn'] += 1
                c['pside'] += same
    pct = lambda a, b: round(100.0 * a / b, 1) if b else float('nan')
    row = dict(ckpt=str(ckpt), exact=pct(c['exact'], c['n']), side=pct(c['side'], c['n']),
               side_poles=pct(c['pside'], c['pn']), side_final=pct(c['fside'], c['fn']),
               steer_final=pct(c['ssteer'], c['sn']), frames=c['n'], final_frames=c['fn'],
               final_pilot_steer_frames=c['sn'], trials=' '.join(map(str, trials)), smooth=smooth,
               scored_at=time.strftime('%Y-%m-%d %H:%M'))
    row['score'] = round((row['side'] + row['steer_final']) / 2, 2)
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('ckpts', nargs='+')
    p.add_argument('--data', default=str(ROOT / 'train_data' / 'heldout'))
    p.add_argument('--smooth', type=float, default=0.7, help='as flown (fly_policy.py --smooth)')
    p.add_argument('--final-x', type=float, default=1.6, help='metres forward where the final straight starts')
    p.add_argument('--csv', help='append the rows to this CSV')
    p.add_argument('--device', default='cpu', help='cpu (as flown) or cuda (faster scoring, same numbers up to float rounding)')
    args = p.parse_args()

    rows = []
    for ck in args.ckpts:
        row = score(ck, args.data, args.smooth, args.final_x, device=args.device)
        rows.append(row)
        print(f"{Path(ck).name:40s} exact {row['exact']:5.1f}  side {row['side']:5.1f}  "
              f"poles {row['side_poles']:5.1f}  final {row['side_final']:5.1f}  "
              f"steer_final {row['steer_final']:5.1f}  score {row['score']:5.1f}")
    if args.csv:
        path = Path(args.csv)
        path.parent.mkdir(parents=True, exist_ok=True)
        new = not path.exists()
        with open(path, 'a', newline='') as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerows(rows)


if __name__ == '__main__':
    main()
