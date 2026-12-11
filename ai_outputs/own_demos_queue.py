"""Overnight queue (Dec 10-11 2026): retrain on staff + own demos, compare on held-out own demos, train the final model.

    python ai_outputs/own_demos_queue.py --data-root C:/Users/<you>/mae345_data

Needs the folders from build_combined.py: <root>/comb (staff + own), <root>/comb_x2 (own twice), <root>/own.
Unattended: every step is logged to checkpoints/own_queue.log, a failed step is logged and skipped.
Results: checkpoints/own_queue_scores.json and models/RESULTS_own_demos.md; final model models/mnv3_combined.pt.
"""
import argparse
import ctypes
import json
import os
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / 'checkpoints'
LOG = CK / 'own_queue.log'
SCORES = CK / 'own_queue_scores.json'
PY = sys.executable
ENV = dict(os.environ, KMP_DUPLICATE_LIB_OK='TRUE', PYTHONUNBUFFERED='1')

FOLDS = {'A': [4, 9, 14, 19, 24, 29, 34, 39], 'B': [6, 11, 16, 21, 26, 31, 36, 41]}   # own trial numbers
CONFIGS = {   # name: (dataset folder, epochs)
    'comb': ('comb', 8),
    'x2': ('comb_x2', 8),
    'own': ('own', 10),
}
BASE = ['--arch', 'mobilenet_v3_small', '--mode', 'classify', '--num-workers', '2']   # = models/mnv3_all.pt settings


def log(msg):
    line = f"{time.strftime('%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(LOG, 'a') as f:
        f.write(line + '\n')


def run(cmd, logfile):
    log('RUN ' + ' '.join(str(c) for c in cmd))
    t0 = time.time()
    with open(logfile, 'w') as f:
        rc = subprocess.call([str(c) for c in cmd], cwd=ROOT, env=ENV, stdout=f, stderr=subprocess.STDOUT)
    log(f'  rc={rc} in {(time.time() - t0) / 60:.1f} min -> {logfile.name}')
    return rc


def score(ckpt, data, trials, tag):
    out = CK / f'score_{tag}.json'
    if out.exists():
        out.unlink()
    rc = run([PY, ROOT / 'ai_outputs' / 'score_folds.py', '--data', data, '--trials', *trials,
              '--ckpt', ckpt, '--json', out], CK / f'score_{tag}.log')
    if rc != 0 or not out.exists():
        return None
    r = json.load(open(out))[0]
    r['tag'] = tag
    allr = json.load(open(SCORES)) if SCORES.exists() else []
    json.dump(allr + [r], open(SCORES, 'w'), indent=1)
    log(f"  SCORE {tag}: same_side {r['same_side']} steer_recall {r['steer_recall']} "
        f"final_steer_recall {r['final_steer_recall']} exact {r['exact']}")
    return r


def best_epoch(name):
    try:
        h = json.load(open(CK / f'{name}_history.json'))
        return max(h, key=lambda e: e['val']['balanced_acc'])['epoch']
    except Exception:
        return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data-root', required=True)
    args = p.parse_args()
    root = Path(args.data_root)
    # keep Windows awake while this runs (ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    except Exception:
        pass
    t_start = time.time()
    log(f'START own-demos queue, data {root}')

    results = {}   # (config, fold) -> score dict
    base = {}
    for fold, own in FOLDS.items():
        trials = [100 + n for n in own]
        base[fold] = score(ROOT / 'models' / 'mnv3_all.pt', root / 'comb', trials, f'baseline_{fold}')

    for fold, own in FOLDS.items():
        trials = [100 + n for n in own]
        for cfg, (folder, epochs) in CONFIGS.items():
            name = f'own_{cfg}_{fold}'
            cmd = [PY, ROOT / 'ai_outputs' / 'train.py', '--data', root / folder, *BASE, '--epochs', epochs,
                   '--name', name, '--val-trials', *trials]
            if cfg == 'x2':
                cmd += ['--exclude-trials', *[200 + n for n in own]]
            if run(cmd, CK / f'{name}_train.log') == 0 and (CK / f'{name}.pt').exists():
                r = score(CK / f'{name}.pt', root / 'comb', trials, name)
                if r:
                    r['best_epoch'] = best_epoch(name)
                    results[(cfg, fold)] = r

    # pick the config with the best mean of same_side and steer_recall over the folds
    table = {}
    for cfg in CONFIGS:
        rs = [results[(cfg, f)] for f in FOLDS if (cfg, f) in results]
        if len(rs) == len(FOLDS):
            table[cfg] = statistics.mean((r['same_side'] + r['steer_recall']) / 2 for r in rs)
    log(f'CONFIG SCORES (mean of same_side and steer_recall over folds): {table}')
    best = max(table, key=table.get) if table else 'comb'
    epochs = [results[(best, f)].get('best_epoch') for f in FOLDS if (best, f) in results]
    epochs = [e for e in epochs if e]
    n_ep = max(4, round(statistics.median(epochs))) if epochs else CONFIGS[best][1]
    log(f'FINAL: config {best}, {n_ep} epochs (best epochs per fold {epochs})')

    folder = CONFIGS[best][0]
    rc = run([PY, ROOT / 'ai_outputs' / 'train.py', '--data', root / folder, *BASE, '--epochs', n_ep,
              '--name', 'mnv3_combined', '--train-all'], CK / 'mnv3_combined_train.log')
    if rc == 0 and (CK / 'mnv3_combined.pt').exists():
        shutil.copy(CK / 'mnv3_combined.pt', ROOT / 'models' / 'mnv3_combined.pt')
        log('copied checkpoints/mnv3_combined.pt -> models/mnv3_combined.pt')

    # write the results table
    lines = ['# Retraining with our own demos (overnight Dec 10-11 2026)', '',
             f'Data: 38 staff demos + 41 own demos (own trial N = trial_{{100+N}} in the merged folders, built by',
             '`ai_outputs/build_combined.py`: own mid-flight hovers and backward steps dropped). All classify,',
             'mobilenet_v3_small, same settings as `mnv3_all.pt`. Scored by `ai_outputs/score_folds.py` on held-out',
             f'own demos (fold A = own {FOLDS["A"]}, fold B = own {FOLDS["B"]}), frames in order, `--smooth 0.7`,',
             'flight action mask. steer_recall = of the frames where the pilot steered, share where the policy steered',
             'the same side (the Dec 10 failure: it flew straight past the box). final_* = from 1.6 m forward.', '',
             '| model | fold | same_side | steer_recall | final_steer_recall | fwd_recall | exact | best epoch |',
             '|---|---|---|---|---|---|---|---|']
    for fold in FOLDS:
        r = base.get(fold)
        if r:
            lines.append(f"| mnv3_all.pt (current, staff only) | {fold} | {r['same_side']} | {r['steer_recall']} | "
                         f"{r['final_steer_recall']} | {r['fwd_recall']} | {r['exact']} | |")
    for (cfg, fold), r in sorted(results.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        lines.append(f"| {cfg} ({CONFIGS[cfg][0]}) | {fold} | {r['same_side']} | {r['steer_recall']} | "
                     f"{r['final_steer_recall']} | {r['fwd_recall']} | {r['exact']} | {r.get('best_epoch')} |")
    lines += ['', f'Config score (mean of same_side and steer_recall over both folds): '
              + ', '.join(f'{k} {v:.3f}' for k, v in table.items()),
              f'Final model: `models/mnv3_combined.pt` = config **{best}** trained on every trial (`--train-all`),',
              f'{n_ep} epochs. Fly it like mnv3_all.pt: `--ckpt models/mnv3_combined.pt --smooth 0.7 --land-distance 2.7`.',
              f'Queue log: `checkpoints/own_queue.log` (total {(time.time() - t_start) / 3600:.1f} h).']
    (ROOT / 'models' / 'RESULTS_own_demos.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    log('wrote models/RESULTS_own_demos.md')
    log(f'ALL DONE in {(time.time() - t_start) / 3600:.1f} h')


if __name__ == '__main__':
    main()
