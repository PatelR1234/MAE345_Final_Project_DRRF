"""Quick layout-7 retrain (Dec 14 2026, ~1 h budget): fine-tune r12, r10, r11, r8 from their own checkpoints on their own
training data + expert demo trial_72 (layout 7: sideways moves right next to poles) x REPEAT, same aug / hover setting,
3 epochs at lr 5e-5. Sequential on the GPU (two jobs at once slowed each ~4x on this laptop). Then a quick benchmark
(clean + dark + hue, 4 held-out sets) of new vs old. Output: checkpoints/l7__*.pt -> models/, training_results/l7/.

  python ai_outputs/l7_quick.py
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
OUT = ROOT / 'training_results' / 'l7'
REPEAT = 8
EPOCHS = 3
# name -> (checkpoint, its training data folder, aug, keep hover weight?)
MODELS = {
    'r12': ('models/r12__scr_b21t3_e12_alldata_s20.pt', 'b21t3_all', 'both', False),
    'r11': ('models/r11__ftr8_exp2thr_both_e4_alldata_s21.pt', 'exp2_thr_all', 'both', False),
    'r10': ('models/r10__ftr3_exp2_e4_alldata_s21.pt', 'exp2_all', 'robust', False),
    'r8':  ('models/r8__ft_comb1thr_e9_rob_ls2_s1.pt', 'comb1_thr', 'robust', True),
}


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / 'queue.log', 'a') as f:
        f.write(line + '\n')


def build(base):
    """train_data/<base>_l7 = <base> + trial_72 (cleaned like own demos) as trial_5072, 5172, ... (REPEAT copies)."""
    out = ROOT / 'train_data' / f'{base}_l7'
    if out.exists():
        return out
    shutil.copytree(ROOT / 'train_data' / base, out)
    src = ROOT / 'imitation_data' / 'trial_72'
    raw = json.load(open(src / 'data_log.json'))
    meta = json.load(open(src / 'metadata.json'))
    clean, n_idle, n_back = clean_own(raw)
    for k in range(REPEAT):
        write_trial(src, out / f'trial_{5072 + 100 * k}', clean, meta)
    log(f'built {out.name}: trial_72 {len(clean)} steps (dropped {n_idle} idle, {n_back} backward) x{REPEAT}')
    return out


def main():
    (OUT / 'logs').mkdir(parents=True, exist_ok=True)
    log('l7 quick retrain start')
    news = []
    for tag, (ck, base, aug, hw) in MODELS.items():
        data = build(base)
        name = f'l7__{tag}_ft_e{EPOCHS}'
        cmd = [PY, '-W', 'ignore', '-u', 'ai_outputs/train.py', '--arch', 'mobilenet_v3_small', '--mode', 'classify',
               '--train-all', '--device', 'cuda', '--num-workers', '12', '--label-smoothing', '0.2', '--aug', aug,
               '--init', ck, '--lr', '5e-5', '--epochs', str(EPOCHS), '--seed', '0', '--name', name, '--data', str(data)]
        if not hw:
            cmd.append('--no-hover-weight')
        log(f'start {name}')
        t0 = time.time()
        with open(OUT / 'logs' / f'{name}.log', 'w') as f:
            rc = subprocess.call(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
        log(f'done {name} (rc {rc}, {(time.time() - t0) / 60:.1f} min)')
        if rc == 0:
            shutil.copyfile(ROOT / 'checkpoints' / f'{name}.pt', ROOT / 'models' / f'{name}.pt')
            news.append(f'models/{name}.pt')
    log(f'copied {news} to models/; quick benchmark')
    with open(OUT / 'bench.log', 'w') as f:
        subprocess.call([PY, '-W', 'ignore', 'ai_outputs/ensemble_eval.py', *news, *[m[0] for m in MODELS.values()],
                         '--sets', 'train_data/heldout', 'train_data/heldout_other', 'train_data/heldout_third',
                         'train_data/heldout_expert', '--conditions', 'clean', 'dark', 'hue', '--out', str(OUT / 'bench')],
                        cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    log('l7 quick retrain finished')


if __name__ == '__main__':
    main()
