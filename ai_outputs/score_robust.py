"""Score checkpoints on the held-out demos, clean AND under each fixed corruption (robust_aug.PERTURBATIONS).

    python ai_outputs/score_robust.py models/mnv3_all.pt checkpoints/x.pt --csv training_results/r3/scores.csv

Needs train_data/heldout (merge_demos.py) and train_data/heldout_<name> (make_synthetic.py). Each set goes
through score_heldout.score (flight path: action mask, --smooth 0.7). Extra columns:
  robust        mean score over the corrupted sets      robust_poles  mean pole-section side agreement
  combined      (clean score + robust) / 2: what robust_queue.py ranks by
  <name>        score on each corrupted set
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
from score_heldout import score

NAMES = list(PERTURBATIONS)
FIELDS = (['ckpt', 'run', 'score', 'side', 'side_poles', 'steer_final', 'robust', 'robust_poles', 'robust_steer',
           'combined'] + NAMES + ['scored_at'])


def score_all(ckpt, device='cuda', smooth=0.7):
    clean = score(ckpt, ROOT / 'train_data' / 'heldout', smooth, 1.6, device=device)
    per = {n: score(ckpt, ROOT / 'train_data' / f'heldout_{n}', smooth, 1.6, device=device) for n in NAMES}
    mean = lambda k: round(sum(r[k] for r in per.values()) / len(per), 2)
    row = dict(ckpt=str(ckpt), run=Path(ckpt).stem.split('__', 1)[-1], score=clean['score'], side=clean['side'],
               side_poles=clean['side_poles'], steer_final=clean['steer_final'],
               robust=mean('score'), robust_poles=mean('side_poles'), robust_steer=mean('steer_final'),
               scored_at=time.strftime('%Y-%m-%d %H:%M'))
    row['combined'] = round((row['score'] + row['robust']) / 2, 2)
    row.update({n: per[n]['score'] for n in NAMES})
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
              f"combined {row['combined']:5.1f}  [{' '.join(f'{n} {row[n]:.0f}' for n in NAMES)}]  "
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
