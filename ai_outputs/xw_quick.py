"""X-pattern / wall / recovery retrain (Dec 14 2026 night), after ai_outputs/own_quick.py.

New own demos 73-92 (86-88 dropped: stopped short), sorted from their paths:
  walls 73-78 (long pure sideways slide at x 0.4-0.85 m), X weaves 79-85 (diagonals), recovery / landing-zone poles 89-92.
Each start model is fine-tuned 3 epochs at lr 5e-5 on its previous training folder + the new demos x4 (cleaned like
merge_demos: mid-flight idle and backward steps dropped), as trial_2RRNN (8000s / 9000s are the third room's).
Two versions per model, trained side by side on the GPU:
  ho  = holds out 76 (wall), 82 (X), 90 (recovery) -> train_data/heldout_xw, used to check the fix worked;
  all = every new demo -> models/xw__<tag>_ft_e3.pt (the ones to fly).
Then: ensemble_eval (heldout_xw, other team, layout 7; clean / dark / hue) and ai_outputs/side_eval.py (sideways behaviour
in flight mode on the held-out wall / X / recovery). Output: training_results/xw/.

  python ai_outputs/xw_quick.py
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
OUT = ROOT / 'training_results' / 'xw'
WALL, XPAT, RECOV = [73, 74, 75, 76, 77, 78], [79, 80, 81, 82, 83, 84, 85], [89, 90, 91, 92]
NEW = WALL + XPAT + RECOV
HOLDOUT = [76, 82, 90]
REPEAT = 4
# tag -> (start checkpoint, previous training folder, aug)
MODELS = {
    'r12': ('models/l7__r12_ft_e3.pt', 'b21t3_all_l7', 'both'),
    'r11': ('models/own__r11_ft_e3.pt', 'exp2_thr_all_l7_own', 'both'),
    'r10': ('models/own__r10_ft_e3.pt', 'exp2_all_l7_own', 'robust'),
}


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / 'queue.log', 'a') as f:
        f.write(line + '\n')


def cleaned(num):
    src = ROOT / 'imitation_data' / f'trial_{num}'
    return src, clean_own(json.load(open(src / 'data_log.json')))[0], json.load(open(src / 'metadata.json'))


def build(base, suffix, skip):
    out = ROOT / 'train_data' / f'{base}_{suffix}'
    if out.exists():
        return out
    shutil.copytree(ROOT / 'train_data' / base, out)
    steps = 0
    for num in NEW:
        if num in skip:
            continue
        src, clean, meta = cleaned(num)
        for r in range(REPEAT):
            write_trial(src, out / f'trial_{20000 + 100 * r + num}', clean, meta)
        steps += len(clean)
    log(f'built {out.name}: + {len(NEW) - len(skip)} new trials x{REPEAT} ({steps} steps each copy)')
    return out


def heldout():
    out = ROOT / 'train_data' / 'heldout_xw'
    if not out.exists():
        for num in HOLDOUT:
            src, clean, meta = cleaned(num)
            write_trial(src, out / f'trial_{100 + num}', clean, meta)
    return out


def train_cmd(name, ck, data, aug):
    return [PY, '-W', 'ignore', '-u', 'ai_outputs/train.py', '--arch', 'mobilenet_v3_small', '--mode', 'classify',
            '--train-all', '--device', 'cuda', '--num-workers', '8', '--label-smoothing', '0.2', '--aug', aug,
            '--init', ck, '--lr', '5e-5', '--epochs', '3', '--seed', '0', '--name', name, '--data', str(data),
            '--no-hover-weight']


def main():
    (OUT / 'logs').mkdir(parents=True, exist_ok=True)
    log('xw retrain start')
    heldout()
    ho, fin = [], []
    for tag, (ck, base, aug) in MODELS.items():
        d_ho = build(base, 'xw_ho', set(HOLDOUT))
        d_all = build(base, 'xw_all', set())
        jobs = {}
        for name, data in ((f'xw__{tag}_ho_e3', d_ho), (f'xw__{tag}_ft_e3', d_all)):
            log(f'start {name}')
            f = open(OUT / 'logs' / f'{name}.log', 'w')
            jobs[name] = (subprocess.Popen(train_cmd(name, ck, data, aug), cwd=ROOT, stdout=f, stderr=subprocess.STDOUT), f, time.time())
        for name, (p, f, t0) in jobs.items():
            rc = p.wait()
            f.close()
            log(f'done {name} (rc {rc}, {(time.time() - t0) / 60:.1f} min)')
            if rc == 0:
                dst = ROOT / 'models' / f'{name}.pt' if name.endswith('_ft_e3') else ROOT / 'checkpoints' / f'{name}.pt'
                if name.endswith('_ft_e3'):
                    shutil.copyfile(ROOT / 'checkpoints' / f'{name}.pt', dst)
                    fin.append(f'models/{name}.pt')
                else:
                    ho.append(f'checkpoints/{name}.pt')
    starts = [m[0] for m in MODELS.values()] + ['models/r11__ftr8_exp2thr_both_e4_alldata_s21.pt',
                                               'models/r12__scr_b21t3_e12_alldata_s20.pt']
    log('benchmark')
    with open(OUT / 'bench.log', 'w') as f:
        subprocess.call([PY, '-W', 'ignore', 'ai_outputs/ensemble_eval.py', *ho, *fin, *starts,
                         '--sets', 'train_data/heldout_xw', 'train_data/heldout_other', 'train_data/heldout_l7',
                         '--conditions', 'clean', 'dark', 'hue', '--out', str(OUT / 'bench')],
                        cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    with open(OUT / 'side_eval.log', 'w') as f:
        subprocess.call([PY, '-W', 'ignore', 'ai_outputs/side_eval.py', *ho, *starts, '--data', 'train_data/heldout_xw',
                         '--out', str(OUT / 'side_eval.json')], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    log('xw retrain finished')


if __name__ == '__main__':
    main()
