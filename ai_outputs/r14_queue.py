"""Round r14 queue (Zenbook, Dec 14 2026): close r12's third-room gap without losing its other gains.
Plan + results: training_results/r14/PLAN.md, SUMMARY.md.

Diagnosis (r12 bench1/2 details): in the third room r12 catches 27-30% of the pilot's forward-left moves, r8 / r3 /
the distilled r12 runner-up 41-49%. Every recipe here starts from r12's winner (scr_b21t3_e12: mnv3_all, 12 epochs,
staff + own x2 + expert x1 + third x3, --aug both, no hover weight) and changes one thing.

Phase 1  seeds 0, 1 of each recipe (r12's 4 winner seeds are the baseline) -> bench1
Phase 2  seeds 2, 3 of the top 2 recipes (+ their combination if both beat the baseline) -> bench2
Phase 3  weight soup of each phase-2 recipe's 4 seeds (+ r12's 4-seed soup) -> bench_soup; best soup's recipe wins
Phase 4  all-data finals of the winner, seeds 20-23 (at least 2, more while --deadline allows) -> their soup
         -> bench_final -> models/r14__<recipe>_alldata_soupN.pt (fly) + models/r14__soup_<recipe>_ho4.pt (held-out)
Resumable (a run with checkpoint + done marker is skipped). Score = r12's: mean over the 4 held-out sets of mean net
correct turns over 7 conditions, flight settings.

  python ai_outputs/r14_queue.py --deadline 21:30
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'ai_outputs'))
import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import time
from collections import defaultdict

import r12_queue as q

OUT = ROOT / 'training_results' / 'r14'
q.OUT, q.LOGS = OUT, OUT / 'logs'          # q.log / q.bench / q.scores write and read here
CK, PY = q.CK, q.PY
BASE = ['--arch', 'mobilenet_v3_small', '--mode', 'classify', '--train-all', '--device', 'cuda', '--num-workers', '12',
        '--label-smoothing', '0.2', '--aug', 'both', '--init', q.MNV3, '--lr', '1e-4']
TEACH_HO, TEACH_ALL, R8 = q.TEACH_HO, q.TEACH_ALL, q.R8

# recipe -> dict(data, epochs, kd: None | 'both' | 'r8', hover_weight: bool)
RECIPES = {
    'kd_b21t3_e12':   dict(data='b21t3', ep=12, kd='both'),     # main bet: r12 data + r3/r8 distillation
    'kdr8_b21t3_e12': dict(data='b21t3', ep=12, kd='r8'),       # third-room teacher only
    'hw_b21t3_e12':   dict(data='b21t3', ep=12, hw=True),       # keep the hover class in the loss (as r3 / r8)
    'scr_b21t5_e12':  dict(data='b21t5', ep=12),                # third room x5
    'scr_b21t3_e18':  dict(data='b21t3', ep=18),                # longer
    'scr_b21t3_e12':  dict(data='b21t3', ep=12),                # r12's winner (finals only, if its soup wins)
}
R12_BASE = [f'checkpoints/r12__scr_b21t3_e12_s{s}.pt' for s in range(4)]
REFS = R12_BASE + [q.R3_HO, 'models/r3__ft_comb1_e9_rob_ls2_s2.pt', 'checkpoints/r8__ft_comb1thr_e9_rob_ls2_s0.pt', R8]
log = q.log


def build(stem):
    """b21t5(_all) = b21t3(_all) + two more copies of every third-room training trial (trial_50NN, trial_60NN)."""
    out = ROOT / 'train_data' / stem
    if out.exists():
        return
    src = ROOT / 'train_data' / stem.replace('t5', 't3')
    if not src.exists():
        q.build_all('b21t3')
    shutil.copytree(src, out)
    for t in sorted(out.glob('trial_70*')):
        for p in (50, 60):
            shutil.copytree(t, out / f'trial_{p}{t.name[-2:]}')
    log(f'built {stem}: {len(list(out.glob("trial_*")))} trials')


def recipe_of(name):
    """'kd+t5_e12' style combination names map onto merged settings."""
    if name in RECIPES:
        return RECIPES[name]
    a, b = name.split('+')
    r = dict(RECIPES[a]); r.update({k: v for k, v in RECIPES[b].items() if k not in ('data', 'ep') or v not in ('b21t3', 12)})
    return r


def train(recipe, seed, final=False):
    r = recipe_of(recipe)
    data = r['data'] + ('_all' if final else '')
    build(data) if 't5' in data else (q.build_all('b21t3') if final else None)
    name = f"r14__{recipe.replace('+', '-')}_{'alldata_' if final else ''}s{seed}"
    marker = q.LOGS / f'{name}.done'
    if marker.exists() and (CK / f'{name}.pt').exists():
        log(f'skip {name} (done)')
        return name
    cmd = [PY, '-W', 'ignore', '-u', 'ai_outputs/train.py', *BASE, '--name', name, '--data', f'train_data/{data}',
           '--epochs', str(r['ep']), '--seed', str(seed)]
    if not r.get('hw'):
        cmd.append('--no-hover-weight')
    if r.get('kd') == 'both':
        cmd += ['--distill', *(TEACH_ALL if final else TEACH_HO), '--distill-weight', '0.5']
    elif r.get('kd') == 'r8':
        cmd += ['--distill', R8, '--distill-weight', '0.5']
    log(f'start {name}')
    t0 = time.time()
    with open(q.LOGS / f'{name}.log', 'w') as f:
        rc = subprocess.call(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    log(f'done {name} (rc {rc}, {(time.time() - t0) / 60:.0f} min)')
    if rc == 0:
        marker.write_text('ok')
    return name


def soup(out, members):
    if not (ROOT / out).exists():
        subprocess.check_call([PY, 'ai_outputs/soup.py', '--out', out, *members], cwd=ROOT)


def recipe_scores(sc, prefix='r14__'):
    by = defaultdict(list)
    for c, per in sc.items():
        m = re.match(rf'{prefix}(.+)_s\d+$', c)
        if m and 'alldata' not in c:
            by[m.group(1)].append(sum(v[1] for v in per.values()) / len(per))
    return {k: sum(v) / len(v) for k, v in by.items()}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--deadline', default='21:30', help='HH:MM today: no run starts that would end after this')
    a = p.parse_args()
    h, m = map(int, a.deadline.split(':'))
    deadline = dt.datetime.now().replace(hour=h, minute=m, second=0)
    q.LOGS.mkdir(parents=True, exist_ok=True)
    log(f'r14 queue start (deadline {deadline:%H:%M})')

    def fits(minutes):
        return dt.datetime.now() + dt.timedelta(minutes=minutes) <= deadline

    # phase 1
    names = [train(r, s) for s in (0, 1) for r in RECIPES if r != 'scr_b21t3_e12']
    q.bench([f'checkpoints/{n}.pt' for n in names] + REFS, 'bench1')
    sc = q.scores(['bench1'])
    rs = rs1 = recipe_scores(sc)
    base = recipe_scores(sc, 'r12__')['scr_b21t3_e12']
    log('phase 1: ' + ', '.join(f'{k} {v:.2f}' for k, v in sorted(rs.items(), key=lambda kv: -kv[1])) + f' | r12 base {base:.2f}')
    top = sorted(rs, key=lambda k: -rs[k])[:2]
    p2 = list(top)
    if all(rs[k] > base for k in top) and not all(RECIPES[k].get('kd') for k in top):
        p2.append('+'.join(top))            # both help and don't conflict: try them together
    log(f'phase 2 recipes: {p2}')
    # phase 2
    names2 = []
    for s in (2, 3):
        for r in p2:
            names2.append(train(r, s))
    for r in p2:
        if '+' in r:                             # the combination also needs seeds 0, 1
            names2 += [train(r, s) for s in (0, 1)]
    q.bench([f'checkpoints/{n}.pt' for n in names2], 'bench2')
    sc = q.scores(['bench1', 'bench2'])
    rs = recipe_scores(sc)
    full = {k.replace('-', '+'): v for k, v in rs.items() if k.replace('-', '+') in p2}
    best4 = max(full, key=full.get)
    log('4-seed scores: ' + ', '.join(f'{k} {v:.2f}' for k, v in full.items()) + f' (r12 {base:.2f})')
    # phase 3: weight soups of each finalist's 4 held-out seeds (r12's 4-seed soup scored 58.7 vs 56.6-57.4 per seed)
    soups = {'scr_b21t3_e12': 'checkpoints/r14__soup_r12x4.pt'}
    for r in p2:
        k = r.replace('+', '-')
        soups[r] = f'checkpoints/r14__soup_{k}.pt'
        soup(soups[r], [f'checkpoints/r14__{k}_s{s}.pt' for s in range(4)])
    q.bench(list(soups.values()), 'bench_soup')
    ss = q.scores(['bench_soup'])
    sscore = {r: sum(v[1] for v in ss[Path(c).stem].values()) / 4 for r, c in soups.items()}
    win = max(sscore, key=sscore.get)
    log('soup scores: ' + ', '.join(f'{k} {v:.2f}' for k, v in sscore.items()) + f' -> finals recipe {win}')
    (OUT / 'selection.json').write_text(json.dumps({'phase1': rs1, 'r12_base': base, 'phase2': p2, '4seed': full,
                                                     'best_4seed': best4, 'soups': sscore, 'winner': win}, indent=1))
    # phase 4: all-data finals (2-4 seeds, deadline permitting) -> soup
    per_run = 35 if recipe_of(win).get('kd') else 26
    finals = []
    for s in (20, 21, 22, 23):
        if len(finals) >= 2 and not fits(per_run + 15):
            break
        finals.append(train(win, s, final=True))
    wkey = win.replace('+', '-')
    fsoup = f'r14__{wkey}_alldata_soup{len(finals)}'
    soup(f'checkpoints/{fsoup}.pt', [f'checkpoints/{n}.pt' for n in finals])
    r12s = 'checkpoints/r14__soup_r12_alldata2.pt'
    soup(r12s, ['models/r12__scr_b21t3_e12_alldata_s20.pt', 'models/r12__scr_b21t3_e12_alldata_s21.pt'])
    q.bench([f'checkpoints/{fsoup}.pt', *[f'checkpoints/{n}.pt' for n in finals], soups[win], r12s,
             'models/r12__scr_b21t3_e12_alldata_s20.pt', q.R3_PICK, R8], 'bench_final')
    ho = f'r14__soup_{wkey}_ho4'
    shutil.copyfile(ROOT / soups[win], ROOT / 'models' / f'{ho}.pt')
    shutil.copyfile(CK / f'{fsoup}.pt', ROOT / 'models' / f'{fsoup}.pt')
    log(f'copied {fsoup} (fly) and {ho} (held-out soup) to models/')
    log('r14 queue finished')


if __name__ == '__main__':
    main()
