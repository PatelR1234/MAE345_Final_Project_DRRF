"""Overfitting / generalisation check: score checkpoints (or an ensemble of them) on our held-out demos AND on
another team's held-out demos, with extra closed-loop-style metrics, through the flight path (mask, --smooth).

    python ai_outputs/overfit_check.py checkpoints/r6__lc_r3_e15_s0_ep*.pt --csv training_results/r6/overfit.csv
    python ai_outputs/overfit_check.py --ensemble models/a.pt models/b.pt --name ens_ab --csv ...

Why (literature): offline accuracy predicts closed-loop driving only weakly, and a validation set from a
different environment predicts it better (Codevilla et al., ECCV 2018); behaviour cloning overfits low-diversity
data and varies a lot between seeds (Codevilla et al., ICCV 2019). train_data/heldout (own demos 8 19 30 41) is
from the same sessions as the training data; train_data/heldout_other (another team, other pole layouts and
colours) is not, as long as the model was not trained on --other data. A gap between the two = overfitting to
our sessions.

Per set (prefix own_ / oth_):
  score, side_poles, steer_final   as score_heldout.py
  nll     mean -log p(pilot action) under the raw (unsmoothed) softmax: calibration on unseen data
  conf    mean smoothed probability of the chosen action
  steer_rate / pilot_steer_rate   % of pole-section frames where the policy / the pilot steers sideways
          (the other team's pilot steers more: 44% vs our 30%, so side_poles there partly rewards steering more)
  steer_poles  of pole-section frames where the pilot steered, % the policy steered the same way
  opp     of those, % it steered the OPPOSITE way (the dangerous error; style-independent)
  flip    left<->right switches of the flown (smoothed, masked) action per 100 frames: the dithering seen
          in the Dec 12 flights. pilot_flip = the same count for the pilot's actions (reference)
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import csv
import math
import time

import cv2
import numpy as np
import torch

from dataloader import CrazyflieILDataset, preprocess_frame  # noqa: E402
from fly_policy import PolicyRunner  # noqa: E402

SETS = {'own': ROOT / 'train_data' / 'heldout', 'oth': ROOT / 'train_data' / 'heldout_other'}
METRICS = ['score', 'side', 'side_poles', 'steer_final', 'nll', 'conf', 'flip', 'pilot_flip',
           'steer_rate', 'pilot_steer_rate', 'opp', 'steer_poles']
FIELDS = ['name', 'gap'] + [f'{s}_{m}' for s in SETS for m in METRICS] + ['ckpts', 'scored_at']


def side(vy):
    return 0 if abs(vy) < 1e-6 else (1 if vy > 0 else -1)


class Ensemble:
    """Averages the raw softmax of several classify checkpoints, then smooths and masks as PolicyRunner does."""
    def __init__(self, ckpts, device, smooth):
        self.runners = [PolicyRunner(c, device=device, smooth=smooth, allow=()) for c in ckpts]
        r = self.runners[0]
        for o in self.runners[1:]:
            assert torch.equal(o.action_set, r.action_set) and o.crop_top == r.crop_top, 'checkpoints differ'
        self.stats, self.action_set, self.allowed, self.smooth = r.stats, r.action_set, r.allowed, smooth
        self.key = {tuple(np.round(a.tolist(), 3)): i for i, a in enumerate(self.action_set)}

    @torch.no_grad()
    def __call__(self, raw, state):
        probs = 0
        for r in self.runners:
            x = preprocess_frame(raw, r.crop_top, r.image_size).to(r.device)
            probs = probs + r.model(x, r.state_tensor(state)).float().cpu()[0].softmax(0)
        probs = probs / len(self.runners)
        self.ema = probs if self.ema is None else self.smooth * self.ema + (1 - self.smooth) * probs
        i = int(self.ema.masked_fill(~self.allowed, -1.0).argmax())
        return self.action_set[i], probs, float(self.ema[i])


def evaluate(policy, data, final_x=1.6):
    c = dict(n=0, side=0, pn=0, pside=0, sn=0, ssteer=0, nll=0.0, nn=0, conf=0.0, flip=0, pflip=0,
             psteer=0, msteer=0, pilsteer=0, opp=0, agree=0)
    trials = sorted(int(d.name.split('_')[1]) for d in Path(data).iterdir() if d.is_dir() and d.name.startswith('trial_'))
    for n in trials:
        ds = CrazyflieILDataset(data, trial_numbers=[n], stats=policy.stats, verbose=False)
        trial = ds.trials[0]
        crop, log = trial['metadata']['crop_top'], trial['data_log']
        x0 = log[ds.samples[0][1]]['state']['x']
        policy.ema = None
        last, plast = 0, 0
        for _, i in ds.samples:
            e = log[i]
            saved = cv2.imread(str(trial['trial_dir'] / e['image_path']))
            raw = np.vstack([np.zeros((crop, saved.shape[1], 3), np.uint8), saved])
            act, probs, conf = policy(raw, e['state'])
            demo = e['action']
            k = policy.key.get(tuple(np.round(demo, 3)))
            if k is not None:
                c['nll'] -= math.log(max(float(probs[k]), 1e-8))
                c['nn'] += 1
            s, ps = side(float(act[1])), side(demo[1])
            if s and last and s != last:
                c['flip'] += 1
            if ps and plast and ps != plast:
                c['pflip'] += 1
            last, plast = (s or last), (ps or plast)
            c['n'] += 1
            c['conf'] += conf
            same = s == ps
            c['side'] += same
            if e['state']['x'] - x0 >= final_x:
                if ps:
                    c['sn'] += 1
                    c['ssteer'] += same
            else:
                c['pn'] += 1
                c['pside'] += same
                c['msteer'] += s != 0
                if ps:
                    c['pilsteer'] += 1
                    c['opp'] += s == -ps
                    c['agree'] += s == ps
    pct = lambda a, b: round(100.0 * a / b, 1) if b else float('nan')
    r = dict(side=pct(c['side'], c['n']), side_poles=pct(c['pside'], c['pn']), steer_final=pct(c['ssteer'], c['sn']),
             nll=round(c['nll'] / max(c['nn'], 1), 3), conf=round(c['conf'] / c['n'], 3),
             flip=round(100.0 * c['flip'] / c['n'], 2), pilot_flip=round(100.0 * c['pflip'] / c['n'], 2),
             steer_rate=pct(c['msteer'], c['pn']), pilot_steer_rate=pct(c['pilsteer'], c['pn']),
             opp=pct(c['opp'], c['pilsteer']), steer_poles=pct(c['agree'], c['pilsteer']))
    r['score'] = round((r['side'] + r['steer_final']) / 2, 2)
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('ckpts', nargs='+')
    p.add_argument('--ensemble', action='store_true', help='score all ckpts as ONE probability-averaged policy')
    p.add_argument('--name', help='row name for --ensemble')
    p.add_argument('--smooth', type=float, default=0.7)
    p.add_argument('--csv')
    p.add_argument('--device', default='cuda')
    p.add_argument('--sets', nargs='+', default=list(SETS), choices=list(SETS), help='which held-out sets')
    a = p.parse_args()
    groups = [a.ckpts] if a.ensemble else [[c] for c in a.ckpts]
    for g in groups:
        t = time.time()
        pol = Ensemble(g, a.device, a.smooth)
        row = dict(name=a.name if a.ensemble and a.name else Path(g[0]).stem.split('__', 1)[-1],
                   ckpts=' '.join(g), scored_at=time.strftime('%Y-%m-%d %H:%M'))
        for s in a.sets:
            d = SETS[s]
            row.update({f'{s}_{m}': v for m, v in evaluate(pol, d).items()})
        if 'own_score' in row and 'oth_score' in row:
            row['gap'] = round(row['own_score'] - row['oth_score'], 2)
        g_ = lambda k: row.get(k, float('nan'))
        print(f"{row['name']:36s} oth opp {g_('oth_opp'):4.1f} steer_poles {g_('oth_steer_poles'):4.1f} rate {g_('oth_steer_rate'):4.1f} | own {g_('own_score'):5.1f} (poles {g_('own_side_poles'):4.1f} nll {g_('own_nll'):.2f} "
              f"flip {g_('own_flip'):4.2f})  other {g_('oth_score'):5.1f} (poles {g_('oth_side_poles'):4.1f} "
              f"steer {g_('oth_steer_final'):4.1f} nll {g_('oth_nll'):.2f} flip {g_('oth_flip'):4.2f})  gap {g_('gap'):5.1f}"
              f"  ({time.time() - t:.0f}s)", flush=True)
        if a.csv:
            path = Path(a.csv)
            path.parent.mkdir(parents=True, exist_ok=True)
            new = not path.exists()
            fields = FIELDS if new else next(csv.reader(open(path)))   # keep an older file's columns
            with open(path, 'a', newline='') as f:
                w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
                if new:
                    w.writeheader()
                w.writerow(row)


if __name__ == '__main__':
    main()
