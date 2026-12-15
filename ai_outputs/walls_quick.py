"""Quick CPU fine-tune of r12 and r10 on the Dec 14 evening demos 73-92 (X patterns / 5-wide walls), ~1 h budget.

Built on the Windows laptop (no GPU, no expert 44-72 or third-room frames), so each model gets only 2 epochs at lr 5e-5
from its own checkpoint on:
  * new demos 73-92 x3, minus the held-out 76 79 85 90 and the short 86 87 88 (1.45-2.11 m forward)
  * every other own demo 02..43 x1 (minus 8 19 30 41, held out as usual) so the older own data isn't forgotten
cleaned like merge_demos.py (mid-flight idle + backward steps dropped). Held-out folders for scoring:
train_data/heldout_walls (76 79 85 90) and train_data/heldout_own4 (8 19 30 41).
Output: models/walls__r12_ft_e2.pt, models/walls__r10_ft_e2.pt, training_results/walls/ (queue.log, logs/).

  python ai_outputs/walls_quick.py            # build + train both
  python ai_outputs/walls_quick.py --build    # only build the data folders
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'ai_outputs'))
import json
import shutil
import subprocess
import time

from merge_demos import write_trial, clean_own

PY = sys.executable
OUT = ROOT / 'training_results' / 'walls'
NEW = range(73, 93)
HOLD_NEW = {76, 79, 85, 90}
SHORT = {86, 87, 88}
HOLD_OWN = {8, 19, 30, 41}
NEW_REPEAT = 3
MODELS = {   # tag -> (start checkpoint, aug)  (both trained with --no-hover-weight, as originally)
    'r12': ('models/r12__scr_b21t3_e12_alldata_s20.pt', 'both'),
    'r10': ('models/r10__ftr3_exp2_e4_alldata_s21.pt', 'robust'),
}


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / 'queue.log', 'a') as f:
        f.write(line + '\n')


def add(src, dst):
    clean, _, _ = clean_own(json.load(open(src / 'data_log.json')))
    if clean:
        write_trial(src, dst, clean, json.load(open(src / 'metadata.json')))
    return len(clean)


def build():
    own = ROOT / 'imitation_data'
    data, h_new, h_own = (ROOT / 'train_data' / n for n in ('walls_ft', 'heldout_walls', 'heldout_own4'))
    for d in (data, h_new, h_own):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    steps = 0
    for n in NEW:
        if n in SHORT:
            continue
        if n in HOLD_NEW:
            add(own / f'trial_{n}', h_new / f'trial_{900 + n}')
            continue
        for c in range(NEW_REPEAT):
            steps += add(own / f'trial_{n}', data / f'trial_{9000 + 100 * c + n}')
    for n in range(2, 44):
        src = own / f'trial_{n:02d}'
        if not (src / 'data_log.json').exists() or not (src / 'images').is_dir():
            continue
        if n in HOLD_OWN:
            add(src, h_own / f'trial_{100 + n}')
        elif n % 2 == 0:
            steps += add(src, data / f'trial_{6000 + n}')
    log(f'built {data.name}: {len(list(data.iterdir()))} trials, {steps} steps')


def main():
    (OUT / 'logs').mkdir(parents=True, exist_ok=True)
    build()
    if '--build' in sys.argv:
        return
    for tag, (ck, aug) in MODELS.items():
        name = f'walls__{tag}_ft_e2'
        cmd = [PY, '-W', 'ignore', '-u', 'ai_outputs/train.py', '--arch', 'mobilenet_v3_small', '--mode', 'classify',
               '--train-all', '--device', 'cpu', '--num-workers', '3', '--label-smoothing', '0.2', '--aug', aug,
               '--no-hover-weight', '--init', ck, '--lr', '5e-5', '--epochs', '2', '--seed', '0', '--name', name,
               '--data', str(ROOT / 'train_data' / 'walls_ft')]
        log(f'start {name}')
        t0 = time.time()
        with open(OUT / 'logs' / f'{name}.log', 'w') as f:
            rc = subprocess.call(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
        log(f'done {name} (rc {rc}, {(time.time() - t0) / 60:.1f} min)')
        if rc == 0:
            shutil.copyfile(ROOT / 'checkpoints' / f'{name}.pt', ROOT / 'models' / f'{name}.pt')
    log('walls quick retrain finished')


if __name__ == '__main__':
    main()
