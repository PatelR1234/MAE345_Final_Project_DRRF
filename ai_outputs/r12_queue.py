"""Round r12 overnight queue (Zenbook, Dec 13-14 2026): plan in training_results/r12/PLAN.md.

Phase 1  screen 5 recipes x seeds 0, 1 -> benchmark
Phase 2  seeds 2, 3 of the top 2 recipes -> benchmark (all 4 seeds)
Phase 3  all-data finals (seeds 20, 21) of the winner -> benchmark vs r3 / r8 / r11 -> models/r12__*.pt
Resumable: a run whose checkpoint + 'done' marker exist is skipped. Score = mean over the 4 test sets of the mean
net correct turns over all 7 conditions (clean + 6 perturbations), flight settings; recipes ranked by the mean over seeds.

  python ai_outputs/r12_queue.py            (from the repo root; log in training_results/r12/queue.log)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import csv
import json
import re
import shutil
import subprocess
import time
from collections import defaultdict

PY = sys.executable
OUT = ROOT / 'training_results' / 'r12'
LOGS = OUT / 'logs'
CK = ROOT / 'checkpoints'
SETS = ['train_data/heldout', 'train_data/heldout_other', 'train_data/heldout_third', 'train_data/heldout_expert']
FT = ['--arch', 'mobilenet_v3_small', '--mode', 'classify', '--train-all', '--device', 'cuda', '--num-workers', '12',
      '--label-smoothing', '0.2', '--no-hover-weight', '--aug', 'both']
MNV3 = 'models/mnv3_all.pt'
R3_HO = 'models/r3__ft_comb1_e9_rob_ls2_s0.pt'        # held-out r3 run (never saw own 8 19 30 41)
R3_PICK = 'models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt'
R8 = 'models/r8__ft_comb1thr_e9_rob_ls2_s1.pt'          # the flown r8 (held-out run: no own / third / expert test trials)
TEACH_HO = [R3_HO, R8]          # screening teachers: saw none of the test trials
TEACH_ALL = [R3_PICK, R8]       # finals teachers

# recipe -> (data folder stem, init, lr, epochs, distill?)
RECIPES = {
    'scr_b22t3_e12':   ('b22t3', MNV3, '1e-4', 12, False),
    'scr_b21t3_e12':   ('b21t3', MNV3, '1e-4', 12, False),
    'kd_b22t3_e12':    ('b22t3', MNV3, '1e-4', 12, True),
    'ftr8_b22t3_e5':   ('b22t3', R8, '5e-5', 5, False),
    'ftr8kd_b22t3_e5': ('b22t3', R8, '5e-5', 5, True),
}
REFS = [R3_HO, 'models/r3__ft_comb1_e9_rob_ls2_s2.pt', 'checkpoints/r8__ft_comb1thr_e9_rob_ls2_s0.pt', R8,
        'models/r11__ftall_exp2thr_both_e12_s0.pt', 'models/r11__ftr8_exp2thr_both_e4_s3.pt']


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / 'queue.log', 'a') as f:
        f.write(line + '\n')


def train(recipe, seed, final=False):
    data, init, lr, ep, kd = RECIPES[recipe]
    name = f"r12__{recipe}_{'alldata_' if final else ''}s{seed}"
    marker = LOGS / f'{name}.done'
    if marker.exists() and (CK / f'{name}.pt').exists():
        log(f'skip {name} (done)')
        return name
    cmd = [PY, '-W', 'ignore', '-u', 'ai_outputs/train.py', *FT, '--name', name, '--data', f"train_data/{data}{'_all' if final else ''}",
           '--init', init, '--lr', lr, '--epochs', str(ep), '--seed', str(seed)]
    if kd:
        cmd += ['--distill', *(TEACH_ALL if final else TEACH_HO), '--distill-weight', '0.5']
    log(f'start {name}')
    with open(LOGS / f'{name}.log', 'w') as f:
        rc = subprocess.call(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    log(f'done {name} (rc {rc})')
    if rc == 0:
        marker.write_text('ok')
    return name


def bench(ckpts, out):
    if (OUT / out / 'results.csv').exists():
        log(f'skip benchmark {out} (exists)')
        return
    log(f'benchmark {out} ({len(ckpts)} checkpoints)')
    with open(OUT / f'{out}.log', 'w') as f:
        subprocess.call([PY, '-W', 'ignore', 'ai_outputs/evaluate_policies.py', *ckpts, '--sets', *SETS,
                         '--no-latency', '--out', str(OUT / out)], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)


def scores(out_dirs):
    """{model: {set: (clean, all7)}} from benchmark results."""
    A = defaultdict(list)
    for d in out_dirs:
        for r in csv.DictReader(open(OUT / d / 'results.csv')):
            s = r['set'].replace('\\', '/').split('/')[-1]
            A[(r['ckpt'], s, r['condition'])].append(float(r['turn_same_flt']) - float(r['wrong_way_flt']))
    res = defaultdict(dict)
    for (c, s, cond), v in A.items():
        res[c].setdefault(s, {})[cond] = sum(v) / len(v)
    out = {}
    for c, per in res.items():
        out[c] = {s: (d['clean'], sum(d.values()) / len(d)) for s, d in per.items()}
    return out


def recipe_scores(sc):
    by = defaultdict(list)
    for c, per in sc.items():
        m = re.match(r'r12__(.+)_s\d+$', c)
        if m and 'alldata' not in c:
            by[m.group(1)].append(sum(v[1] for v in per.values()) / len(per))
    return {k: sum(v) / len(v) for k, v in by.items()}


def build_all(stem):
    """All-data version of a screening folder: nothing held out, all 17 third-room trials x3."""
    out = ROOT / 'train_data' / f'{stem}_all'
    if out.exists():
        return
    reps = {'b22t3': ['--own-repeat', '2', '--expert-repeat', '2'], 'b21t3': ['--own-repeat', '2', '--expert-repeat', '2']}[stem]
    subprocess.check_call([PY, 'ai_outputs/merge_demos.py', '--out', str(out), *reps, '--expert-from', '44',
                           '--exclude', '56', '--holdout', '--expert-holdout'], cwd=ROOT)
    if stem == 'b21t3':     # expert x1: drop the second copies (trial 2NN for expert N >= 44)
        for n in range(44, 72):
            shutil.rmtree(out / f'trial_{200 + n}', ignore_errors=True)
    for t in sorted((ROOT / 'train_data' / 'thr_17').glob('trial_70*')):
        for p in (70, 80, 90):
            shutil.copytree(t, out / f'trial_{p}{t.name[-2:]}', dirs_exist_ok=True)
    log(f'built {out.name}: {len(list(out.glob("trial_*")))} trials')


def main():
    LOGS.mkdir(parents=True, exist_ok=True)
    log('r12 queue start')
    # phase 1
    names = [train(r, s) for s in (0, 1) for r in RECIPES]
    bench([f'checkpoints/{n}.pt' for n in names] + REFS, 'bench1')
    rs = recipe_scores(scores(['bench1']))
    top = sorted(rs, key=lambda k: -rs[k])[:2]
    log('phase 1 recipe scores: ' + ', '.join(f'{k} {v:.2f}' for k, v in sorted(rs.items(), key=lambda kv: -kv[1])))
    log(f'phase 2 recipes: {top}')
    # phase 2
    names2 = [train(r, s) for s in (2, 3) for r in top]
    bench([f'checkpoints/{n}.pt' for n in names2], 'bench2')
    rs = recipe_scores(scores(['bench1', 'bench2']))
    win = max(top, key=lambda k: rs[k])
    log('4-seed scores: ' + ', '.join(f'{k} {rs[k]:.2f}' for k in top) + f' -> winner {win}')
    (OUT / 'selection.json').write_text(json.dumps({'phase1': rs, 'top': top, 'winner': win}, indent=1))
    # phase 3
    build_all(RECIPES[win][0])
    finals = [train(win, s, final=True) for s in (20, 21)]
    sc = scores(['bench1', 'bench2'])
    best_ho = max((c for c in sc if re.match(rf'r12__{re.escape(win)}_s\d+$', c)),
                  key=lambda c: sum(v[1] for v in sc[c].values()))
    bench([f'checkpoints/{n}.pt' for n in finals] + [f'checkpoints/{best_ho}.pt', R3_PICK, R8,
          'models/r11__ftr8_exp2thr_both_e4_alldata_s21.pt', 'models/r11__ftall_exp2thr_both_e12_alldata_s21.pt'], 'bench_final')
    for n in finals + [best_ho]:
        shutil.copyfile(CK / f'{n}.pt', ROOT / 'models' / f'{n}.pt')
    log(f'copied {finals + [best_ho]} to models/')
    log('r12 queue finished')


if __name__ == '__main__':
    main()
