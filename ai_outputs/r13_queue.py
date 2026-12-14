"""Round r13 (Dec 14 2026 early morning, Zenbook): r12's winning data recipe on a different architecture.

Run with --wait --no-kd (Dec 14): waits for r12_queue.py, then uses r12's winning data mix without distillation.
(Sharing the GPU with r12 was tried: r12's epochs went 100 -> 388 s, so the two run one after the other.)
Without --wait: r12's main-plan data (b22t3: staff + own x2 + expert x2 + third room x3), no distillation (halves epoch time),
from ImageNet weights on two bigger backbones: resnet18 and mobilenet_v3_large (lr 3e-4, 15 epochs).
  A  both archs, seeds 0, 1 -> benchmark vs r12 / r3 / r8 -> pick the arch (mean all7 over the 4 test sets, as r12)
  B  all-data finals (seeds 20, 21) of the picked arch -> benchmark -> models/r13__*.pt
  C  extra held-out seeds (2, 3) of the picked arch while time allows -> benchmark
Deadline: no run starts unless its estimated end (from measured epoch times) is before --deadline (default 08:45).

  python ai_outputs/r13_queue.py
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

import r12_queue as q

OUT = ROOT / 'training_results' / 'r13'
LOGS = OUT / 'logs'
ARCHS = ['resnet18', 'mobilenet_v3_large']
EPOCHS = 15
EST = {a: 150.0 for a in ARCHS}     # seconds per epoch, updated from the logs


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / 'queue.log', 'a') as f:
        f.write(line + '\n')


def deadline_ok(arch, epochs, deadline, extra=0):
    end = dt.datetime.now() + dt.timedelta(seconds=EST[arch] * epochs + 60 + extra)
    return end <= deadline


def measure(arch, logfile):
    ts = [float(m) for m in re.findall(r'\((\d+)s\)', Path(logfile).read_text(errors='ignore'))]
    if ts:
        EST[arch] = sum(ts) / len(ts)


def train(arch, sel, seed, final=False):
    data, kd = sel['data'], sel['kd']
    tag = {'resnet18': 'rn18', 'mobilenet_v3_large': 'mnv3l'}[arch]
    name = f"r13__{tag}_{data}{'_kd' if kd else ''}_e{EPOCHS}_{'alldata_' if final else ''}s{seed}"
    marker = LOGS / f'{name}.done'
    if marker.exists() and (q.CK / f'{name}.pt').exists():
        log(f'skip {name} (done)')
        return name
    cmd = [q.PY, '-W', 'ignore', '-u', 'ai_outputs/train.py', '--arch', arch, '--mode', 'classify', '--train-all',
           '--device', 'cuda', '--num-workers', '12', '--label-smoothing', '0.2', '--no-hover-weight', '--aug', 'both',
           '--lr', '3e-4', '--epochs', str(EPOCHS), '--seed', str(seed), '--name', name,
           '--data', f"train_data/{data}{'_all' if final else ''}"]
    if kd:
        cmd += ['--distill', *(q.TEACH_ALL if final else q.TEACH_HO), '--distill-weight', '0.5']
    log(f'start {name} (est {EST[arch] * EPOCHS / 60:.0f} min)')
    with open(LOGS / f'{name}.log', 'w') as f:
        rc = subprocess.call(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    measure(arch, LOGS / f'{name}.log')
    log(f'done {name} (rc {rc}, {EST[arch]:.0f} s/epoch)')
    if rc == 0:
        marker.write_text('ok')
        return name
    return None


def bench(ckpts, out):
    log(f'benchmark {out} ({len(ckpts)} checkpoints)')
    with open(OUT / f'{out}.log', 'w') as f:
        subprocess.call([q.PY, '-W', 'ignore', 'ai_outputs/evaluate_policies.py', *ckpts, '--sets', *q.SETS,
                         '--no-latency', '--out', str(OUT / out)], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--deadline', default='08:45')
    p.add_argument('--wait', action='store_true', help="wait for r12 and use its winner's data / distillation")
    p.add_argument('--no-kd', action='store_true', help='never distill (epochs ~2x faster)')
    a = p.parse_args()
    hh, mm = map(int, a.deadline.split(':'))
    now = dt.datetime.now()
    deadline = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if deadline < now:
        deadline += dt.timedelta(days=1)
    LOGS.mkdir(parents=True, exist_ok=True)
    if a.wait:
        log(f'r13 queue: waiting for r12 (deadline {deadline:%m-%d %H:%M})')
        r12log = q.OUT / 'queue.log'
        while 'r12 queue finished' not in (r12log.read_text() if r12log.exists() else ''):
            time.sleep(60)
        win = json.loads((q.OUT / 'selection.json').read_text())['winner']
        data, _, _, _, kd = q.RECIPES[win]
        sel = {'r12_winner': win, 'data': data, 'kd': kd and not a.no_kd}
    else:
        sel = {'r12_winner': None, 'data': 'b22t3', 'kd': False}
    log(f'r13 queue start (deadline {deadline:%m-%d %H:%M}): data {sel["data"]}, distill {sel["kd"]}')
    r12_models = sorted(str(x.relative_to(ROOT)) for x in (ROOT / 'models').glob('r12__*.pt'))
    r12_ho = [m for m in r12_models if 'alldata' not in m]
    refs = r12_ho + [q.R3_HO, q.R8]

    # A: both archs, seeds 0, 1
    names = []
    for seed in (0, 1):
        for arch in ARCHS:
            if deadline_ok(arch, EPOCHS, deadline, extra=2 * EPOCHS * max(EST.values()) + 1500):   # room left for the finals
                n = train(arch, sel, seed)
                if n:
                    names.append((arch, n))
            else:
                log(f'skip {arch} seed {seed}: would end too late for the finals')
    bench([f'checkpoints/{n}.pt' for _, n in names] + refs, 'benchA')
    sc = q.scores([str(OUT / 'benchA')])
    arch_score = {}
    for arch in ARCHS:
        v = [sum(x[1] for x in sc[n].values()) / len(sc[n]) for a2, n in names if a2 == arch and n in sc]
        if v:
            arch_score[arch] = sum(v) / len(v)
    best = max(arch_score, key=arch_score.get)
    sel.update(arch_scores=arch_score, arch=best,
               refs={Path(r).stem: sum(x[1] for x in sc[Path(r).stem].values()) / len(sc[Path(r).stem]) for r in refs})
    (OUT / 'selection.json').write_text(json.dumps(sel, indent=1))
    log(f'arch scores {arch_score} -> {best}; refs {sel["refs"]}')

    # B: finals
    q.build_all(sel['data'])
    finals = []
    for seed in (20, 21):
        if deadline_ok(best, EPOCHS, deadline, extra=600):
            n = train(best, sel, seed, final=True)
            if n:
                finals.append(n)
        else:
            log(f'skip final seed {seed}: past the deadline')
    best_ho = max((n for a2, n in names if a2 == best), key=lambda n: sum(x[1] for x in sc[n].values()))
    r12_all = [m for m in r12_models if 'alldata' in m]
    bench([f'checkpoints/{n}.pt' for n in finals] + [f'checkpoints/{best_ho}.pt'] + r12_all + [q.R3_PICK, q.R8], 'bench_final')
    for n in finals + [best_ho]:
        shutil.copyfile(q.CK / f'{n}.pt', ROOT / 'models' / f'{n}.pt')
    log(f'copied {finals + [best_ho]} to models/')

    # C: more held-out seeds while time allows
    extra = []
    for seed in (2, 3):
        if deadline_ok(best, EPOCHS, deadline, extra=900):
            n = train(best, sel, seed)
            if n:
                extra.append(n)
    if extra:
        bench([f'checkpoints/{n}.pt' for n in extra], 'benchC')
    log('r13 queue finished')


if __name__ == '__main__':
    main()
