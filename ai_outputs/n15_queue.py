"""Overnight Dec 15 2026 queue: refine the flight pick l7__r12_ft_e3 (eval #18, flown with --side-to-diag 0.45).

Phase ho: fine-tunes of models/l7__r12_ft_e3.pt on b21t3_all_l7 + the X / wall / recovery demos 73-92 holding out
76 / 82 / 90 (train_data/heldout_xw), varying copies (x2 / x4 / x8), epochs, lr and seed, to see which recipe keeps
#18's behaviour and adds the wall / X fix; scored by ai_outputs/flight_bench.py with the flight settings.
Phase all: the chosen recipe on every demo, several seeds -> checkpoints/n15__*.pt (+ soup).

  python ai_outputs/n15_queue.py ho
  python ai_outputs/n15_queue.py all --recipe x4_e3 --seeds 0 1 2 3
Output: training_results/n15/ (queue.log, logs/).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'ai_outputs'))
import argparse
import json
import shutil
import subprocess
import time

from merge_demos import write_trial, clean_own

PY = sys.executable
OUT = ROOT / 'training_results' / 'n15'
NEW = [73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 89, 90, 91, 92]
HOLDOUT = [76, 82, 90]
START = 'models/l7__r12_ft_e3.pt'
BASE = 'b21t3_all_l7'
# recipe -> (copies of the new demos, epochs, lr[, aug[, extra train.py args]]); aug default 'both' (= l7__r12's)
RECIPES = {
    # learning without forgetting: distill from the start model (teacher sees the clean frame) while fine-tuning
    'x2_e3_d05': (2, 3, 5e-5, 'both', ['--distill', START, '--distill-weight', '0.5']),
    'x2_e3_d1': (2, 3, 5e-5, 'both', ['--distill', START, '--distill-weight', '1.0']),
    'x2_e3_both2': (2, 3, 5e-5, 'both2'),
    'x1_e3': (1, 3, 5e-5),
    'x4_e3_both2': (4, 3, 5e-5, 'both2'),   # + hard shadows etc.: xw lost 15 points on the stripes set
    'x8_e3_both2': (8, 3, 5e-5, 'both2'),
    'x4_e5_both2': (4, 5, 5e-5, 'both2'),
    'x4_e3': (4, 3, 5e-5),        # = the xw__r12 recipe (seed 0 already in checkpoints/xw__r12_ho_e3.pt)
    'x2_e3': (2, 3, 5e-5),
    'x8_e3': (8, 3, 5e-5),
    'x4_e2_lr3': (4, 2, 3e-5),
    'x4_e5': (4, 5, 5e-5),
}
HO3_JOBS = [('x2_e3_d05', 0), ('x2_e3_d1', 0)]
HO2_JOBS = [('x2_e3_both2', 0), ('x2_e3_both2', 1), ('x1_e3', 0), ('x2_e3', 2), ('x4_e3_both2', 0), ('x1_e3', 1)]
HO_JOBS = [('x4_e3', 1), ('x4_e3', 2), ('x2_e3', 0), ('x2_e3', 1), ('x8_e3', 0), ('x4_e2_lr3', 0), ('x4_e5', 0),
           ('x8_e3', 1)]


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / 'queue.log', 'a') as f:
        f.write(line + '\n')


def build(copies, holdout):
    out = ROOT / 'train_data' / f"{BASE}_xw{copies}_{'ho' if holdout else 'all'}"
    if out.exists():
        return out
    shutil.copytree(ROOT / 'train_data' / BASE, out)
    for num in NEW:
        if holdout and num in HOLDOUT:
            continue
        src = ROOT / 'imitation_data' / f'trial_{num}'
        clean = clean_own(json.load(open(src / 'data_log.json')))[0]
        meta = json.load(open(src / 'metadata.json'))
        for r in range(copies):
            write_trial(src, out / f'trial_{20000 + 100 * r + num}', clean, meta)
    log(f'built {out.name}')
    return out


def train(name, recipe, seed, holdout):
    copies, epochs, lr, aug, extra = (RECIPES[recipe] + ('both', []))[:5]
    data = build(copies, holdout)
    ck = ROOT / 'checkpoints' / f'{name}.pt'
    if ck.exists():
        log(f'skip {name} (exists)')
        return
    cmd = [PY, '-W', 'ignore', '-u', 'ai_outputs/train.py', '--arch', 'mobilenet_v3_small', '--mode', 'classify',
           '--train-all', '--device', 'cuda', '--num-workers', '8', '--label-smoothing', '0.2', '--aug', aug,
           '--init', START, '--lr', str(lr), '--epochs', str(epochs), '--seed', str(seed), '--name', name,
           '--data', str(data), '--no-hover-weight', *extra]
    log(f'start {name}')
    t0 = time.time()
    with open(OUT / 'logs' / f'{name}.log', 'w') as f:
        rc = subprocess.call(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    log(f'done {name} (rc {rc}, {(time.time() - t0) / 60:.1f} min)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('phase', choices=['ho', 'ho2', 'ho3', 'all'])
    ap.add_argument('--recipe', default='x4_e3')
    ap.add_argument('--seeds', type=int, nargs='+', default=[0, 1, 2, 3])
    ap.add_argument('--until', default=None, help='HH:MM: start no new run after this time')
    a = ap.parse_args()
    (OUT / 'logs').mkdir(parents=True, exist_ok=True)
    jobs = HO_JOBS if a.phase == 'ho' else HO2_JOBS if a.phase == 'ho2' else HO3_JOBS if a.phase == 'ho3' else [(a.recipe, s) for s in a.seeds]
    for recipe, seed in jobs:
        if a.until and time.strftime('%H:%M') >= a.until:
            log(f'stop: past {a.until}')
            break
        train(f"n15__{'all' if a.phase == 'all' else 'ho'}_{recipe}_s{seed}", recipe, seed, a.phase != 'all')
    log(f'phase {a.phase} finished')


if __name__ == '__main__':
    main()
