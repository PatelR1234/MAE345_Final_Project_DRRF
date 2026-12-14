"""Quick reinforcement on all of our own recorded demos (Dec 14 2026, ~1 h budget), after ai_outputs/l7_quick.py.
Each l7 model (r12 / r11 / r10 / r8 + trial_72) is fine-tuned 3 more epochs at lr 5e-5 on its l7 training folder + one
extra copy of every own demo with a log and frames (imitation_data trial_02..72, minus 56: no state), cleaned like
merge_demos does (mid-flight idle and backward steps dropped), as trial_60NN. Then a weight soup of each model's
l7 + own versions, and a quick benchmark (clean / dark / hue). Output: models/own__*.pt, training_results/own/.

  python ai_outputs/own_quick.py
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
OUT = ROOT / 'training_results' / 'own'
EXCLUDE = {56}
# tag -> (start checkpoint, l7 data folder, aug, keep hover weight?)
MODELS = {
    'r12': ('models/l7__r12_ft_e3.pt', 'b21t3_all_l7', 'both', False),
    'r11': ('models/l7__r11_ft_e3.pt', 'exp2_thr_all_l7', 'both', False),
    'r10': ('models/l7__r10_ft_e3.pt', 'exp2_all_l7', 'robust', False),
    'r8':  ('models/l7__r8_ft_e3.pt', 'comb1_thr_l7', 'robust', True),
}


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / 'queue.log', 'a') as f:
        f.write(line + '\n')


def build(base):
    out = ROOT / 'train_data' / f'{base}_own'
    if out.exists():
        return out
    shutil.copytree(ROOT / 'train_data' / base, out)
    n = steps = 0
    for src in sorted((ROOT / 'imitation_data').glob('trial_*')):
        num = int(src.name.split('_')[1])
        if num in EXCLUDE or not (src / 'data_log.json').exists() or not (src / 'images').is_dir():
            continue
        clean, _, _ = clean_own(json.load(open(src / 'data_log.json')))
        if clean:
            write_trial(src, out / f'trial_{6000 + num}', clean, json.load(open(src / 'metadata.json')))
            n += 1
            steps += len(clean)
    log(f'built {out.name}: + {n} own trials ({steps} steps)')
    return out


def main():
    (OUT / 'logs').mkdir(parents=True, exist_ok=True)
    log('own quick retrain start')
    news = []
    for tag, (ck, base, aug, hw) in MODELS.items():
        data = build(base)
        name = f'own__{tag}_ft_e3'
        cmd = [PY, '-W', 'ignore', '-u', 'ai_outputs/train.py', '--arch', 'mobilenet_v3_small', '--mode', 'classify',
               '--train-all', '--device', 'cuda', '--num-workers', '12', '--label-smoothing', '0.2', '--aug', aug,
               '--init', ck, '--lr', '5e-5', '--epochs', '3', '--seed', '0', '--name', name, '--data', str(data)]
        if not hw:
            cmd.append('--no-hover-weight')
        log(f'start {name}')
        t0 = time.time()
        with open(OUT / 'logs' / f'{name}.log', 'w') as f:
            rc = subprocess.call(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
        log(f'done {name} (rc {rc}, {(time.time() - t0) / 60:.1f} min)')
        if rc != 0:
            continue
        shutil.copyfile(ROOT / 'checkpoints' / f'{name}.pt', ROOT / 'models' / f'{name}.pt')
        soup = f'models/own__{tag}_soup_l7own.pt'
        subprocess.call([PY, 'ai_outputs/soup.py', '--out', soup, ck, f'models/{name}.pt'], cwd=ROOT)
        news += [f'models/{name}.pt', soup]
    log(f'models: {news}; quick benchmark')
    olds = ['models/r12__scr_b21t3_e12_alldata_s20.pt', 'models/r11__ftr8_exp2thr_both_e4_alldata_s21.pt',
            'models/r10__ftr3_exp2_e4_alldata_s21.pt', 'models/r8__ft_comb1thr_e9_rob_ls2_s1.pt']
    with open(OUT / 'bench.log', 'w') as f:
        subprocess.call([PY, '-W', 'ignore', 'ai_outputs/ensemble_eval.py', *news, *[m[0] for m in MODELS.values()], *olds,
                         '--sets', 'train_data/heldout_other', 'train_data/heldout_l7', 'train_data/heldout', 'train_data/heldout_third',
                         '--conditions', 'clean', 'dark', 'hue', '--out', str(OUT / 'bench')],
                        cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    log('own quick retrain finished')


if __name__ == '__main__':
    main()
