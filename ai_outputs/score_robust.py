"""Score checkpoints on the held-out demos, clean AND under each fixed corruption (robust_aug.PERTURBATIONS).

    python ai_outputs/score_robust.py models/mnv3_all.pt checkpoints/x.pt --csv training_results/r3/scores.csv

Needs train_data/heldout (merge_demos.py) and train_data/heldout_<name> (make_synthetic.py). Each set goes
through score_heldout.score (flight path: action mask, --smooth 0.7). Extra columns:
  robust        mean score over the corrupted sets      robust_poles  mean pole-section side agreement
  combined      (clean score + robust) / 2: what robust_queue.py ranked by in r3
  <name>        score on each corrupted set
  unseen        mean score over the 6 corruptions of unseen_corrupt.py (train_data/heldout_u_<name>, from
                make_synthetic.py --unseen): none of them is produced by any training augmentation
  unseen_poles  their mean pole-section agreement
  total         (clean + robust + unseen) / 3: what robust_queue.py ranks by from round E (r4)
  other         score on another team's held-out demos (train_data/heldout_other, merge_demos.py --other):
                same room and goal box, other pole layouts / colours
  total4        (clean + robust + unseen + other) / 4: what robust_queue.py ranks by from round F (r5)
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import csv
import time

from robust_aug import PERTURBATIONS
from unseen_corrupt import UNSEEN
from score_heldout import score

NAMES = list(PERTURBATIONS)
UNAMES = [f'u_{n}' for n in UNSEEN]
FIELDS = (['ckpt', 'run', 'score', 'side', 'side_poles', 'steer_final', 'robust', 'robust_poles', 'robust_steer',
           'combined', 'unseen', 'unseen_poles', 'unseen_steer', 'total', 'other', 'other_poles', 'other_steer',
           'total4'] + NAMES + UNAMES + ['scored_at'])


def score_all(ckpt, device='cuda', smooth=0.7):
    clean = score(ckpt, ROOT / 'train_data' / 'heldout', smooth, 1.6, device=device)
    per = {n: score(ckpt, ROOT / 'train_data' / f'heldout_{n}', smooth, 1.6, device=device) for n in NAMES}
    upr = {n: score(ckpt, ROOT / 'train_data' / f'heldout_{n}', smooth, 1.6, device=device) for n in UNAMES}
    mean = lambda k, d=per: round(sum(r[k] for r in d.values()) / len(d), 2)
    row = dict(ckpt=str(ckpt), run=Path(ckpt).stem.split('__', 1)[-1], score=clean['score'], side=clean['side'],
               side_poles=clean['side_poles'], steer_final=clean['steer_final'],
               robust=mean('score'), robust_poles=mean('side_poles'), robust_steer=mean('steer_final'),
               scored_at=time.strftime('%Y-%m-%d %H:%M'))
    row['combined'] = round((row['score'] + row['robust']) / 2, 2)
    row.update(unseen=mean('score', upr), unseen_poles=mean('side_poles', upr), unseen_steer=mean('steer_final', upr))
    row['total'] = round((row['score'] + row['robust'] + row['unseen']) / 3, 2)
    od = ROOT / 'train_data' / 'heldout_other'
    if od.is_dir():
        o = score(ckpt, od, smooth, 1.6, device=device)
        row.update(other=o['score'], other_poles=o['side_poles'], other_steer=o['steer_final'])
        row['total4'] = round((row['score'] + row['robust'] + row['unseen'] + row['other']) / 4, 2)
    row.update({n: per[n]['score'] for n in NAMES})
    row.update({n: upr[n]['score'] for n in UNAMES})
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('ckpts', nargs='+')
    p.add_argument('--csv')
    p.add_argument('--device', default='cuda')
    args = p.parse_args()
    for ck in args.ckpts:
        t = time.time()
        row = score_all(ck, args.device)
        print(f"{row['run']:40s} clean {row['score']:5.1f} (poles {row['side_poles']:4.1f}, steer_final "
              f"{row['steer_final']:4.1f})  robust {row['robust']:5.1f} (poles {row['robust_poles']:4.1f})  "
              f"combined {row['combined']:5.1f}  unseen {row['unseen']:5.1f} (poles {row['unseen_poles']:4.1f})  "
              f"total {row['total']:5.1f}  other {row.get('other', 0):5.1f} (poles {row.get('other_poles', 0):4.1f}, "
              f"steer_final {row.get('other_steer', 0):4.1f})  total4 {row.get('total4', 0):5.1f}  [{' '.join(f'{n} {row[n]:.0f}' for n in NAMES + UNAMES)}]  "
              f"({time.time() - t:.0f}s)", flush=True)
        if args.csv:
            path = Path(args.csv)
            path.parent.mkdir(parents=True, exist_ok=True)
            new = not path.exists()
            with open(path, 'a', newline='') as f:
                w = csv.DictWriter(f, fieldnames=FIELDS)
                if new:
                    w.writeheader()
                w.writerow(row)


if __name__ == '__main__':
    main()
