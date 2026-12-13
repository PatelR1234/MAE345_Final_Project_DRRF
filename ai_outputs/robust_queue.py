"""Robustness training rounds (Dec 12 2026, Zenbook): train, score clean + corrupted, rank, repeat.

    python ai_outputs/robust_queue.py --round A --until 04:30
    python ai_outputs/robust_queue.py --round B --until 08:40 --final-all 2

Every run is scored by score_robust.py (clean held-out demos + 7 corruptions) and ranked by
combined = (clean score + robust score) / 2. A recipe is eligible only if its mean CLEAN pole-section
agreement stays within POLE_TOLERANCE of mnv3_all's (the same rule as training_queue.py).
Phase 1: every recipe of the round x seeds 0,1,2 (round-robin). Phase 2: more seeds of the best two
eligible recipes (2:1) until --until minus the time kept for --final-all runs (best recipe retrained
with the held-out demos too). Top 3 eligible runs + the all-data runs -> models/r3__<run>.pt.
Resumable: a run with training_results/r3/done/<run> is not retrained. All rounds share one
scores.csv, so later rounds rank against everything trained so far.

Round E (`--out r4`, Dec 12 midday): results in training_results/r4, checkpoints r4__<run>.pt, ranked by
total = (clean + robust + unseen) / 3, where unseen = 6 corruptions no training augmentation makes
(unseen_corrupt.py). Reference r3 checkpoints rescored with the unseen sets go in r4/refs.csv (read too).
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

import argparse
import csv
import datetime as dt
import shutil
import subprocess
import time
from collections import defaultdict

PY = sys.executable
BASELINE = ROOT / 'models' / 'mnv3_all.pt'
OUT = ROOT / 'training_results' / 'r3'
PREFIX = 'r3'
RANK = 'combined'
POLE_TOLERANCE = 3.0
ROBUST_POLE_TOLERANCE = 5.0   # mean pole agreement under the corruptions vs mnv3_all's (added in round C)
MERGE = {
    'comb_1': ['--own-repeat', '1'],
    'comb_2': ['--own-repeat', '2'],
    'syn1': ['--own-repeat', '1', '--synthetic', 'synthetic_data/v1'],
    'syn2': ['--own-repeat', '1', '--synthetic', 'synthetic_data/v1', 'synthetic_data/v2'],
    'oth_1': ['--own-repeat', '1', '--other', 'other_team_data'],
    'oth_own2': ['--own-repeat', '2', '--other', 'other_team_data'],
}
FT = ['--init', str(BASELINE), '--lr', '1e-4']
TEACHER_R3 = ROOT / 'models' / 'r3__ft_comb1_e9_rob_ls2_s2.pt'
R4_BEST = ROOT / 'models' / 'r4__ft_comb1_e9_rob2_cons_s13.pt'
R2C = ['--aug', 'robust2', '--label-smoothing', '0.2', '--consistency', '1']
SCRATCH = ['--lr', '3e-4']
ROUNDS = {
    # A: does robust aug / synthetic data cost clean accuracy, and how much robustness does it buy?
    'A': {
        'ft_comb1_e6_base': ('comb_1', 6, FT + ['--aug', 'default']),      # control (= Mac's best recipe)
        'ft_comb1_e6_rob': ('comb_1', 6, FT + ['--aug', 'robust']),
        'ft_syn1_e4_base': ('syn1', 4, FT + ['--aug', 'default']),
        'ft_syn1_e4_rob': ('syn1', 4, FT + ['--aug', 'robust']),
        'scratch_syn1_e6_rob': ('syn1', 6, SCRATCH + ['--aug', 'robust']),
    },
    # B: tune around A's leader (fine-tune on real demos + robust aug): strength, both augs, longer.
    'B': {
        'ft_comb1_e6_rob': ('comb_1', 6, FT + ['--aug', 'robust']),
        'ft_comb1_e6_rob06': ('comb_1', 6, FT + ['--aug', 'robust', '--aug-strength', '0.6']),
        'ft_comb1_e6_rob15': ('comb_1', 6, FT + ['--aug', 'robust', '--aug-strength', '1.5']),
        'ft_comb1_e6_both': ('comb_1', 6, FT + ['--aug', 'both']),
        'ft_comb1_e9_rob': ('comb_1', 9, FT + ['--aug', 'robust']),
    },
    # C: B's leader is robust aug at 9 epochs; 1.5x strength holds poles best under corruption but steers less.
    # Longer training for the strong aug, more own-demo weight with aug, and 12 epochs.
    'C': {
        'ft_comb1_e9_rob': ('comb_1', 9, FT + ['--aug', 'robust']),
        'ft_comb1_e9_rob15': ('comb_1', 9, FT + ['--aug', 'robust', '--aug-strength', '1.5']),
        'ft_comb1_e12_rob': ('comb_1', 12, FT + ['--aug', 'robust']),
        'ft_comb2_e9_rob': ('comb_2', 9, FT + ['--aug', 'robust']),
    },
    # D: new robustness levers on C's leaders (robust aug, 9 epochs): occlusion, regularization, gentler LR.
    'D': {
        'ft_comb1_e9_rob': ('comb_1', 9, FT + ['--aug', 'robust']),
        'ft_comb1_e9_rob15': ('comb_1', 9, FT + ['--aug', 'robust', '--aug-strength', '1.5']),
        'ft_comb1_e9_rob_cut': ('comb_1', 9, FT + ['--aug', 'robust', '--cutout', '0.5']),
        'ft_comb1_e9_rob_do5': ('comb_1', 9, FT + ['--aug', 'robust', '--dropout', '0.5']),
        'ft_comb1_e9_rob_ls2': ('comb_1', 9, FT + ['--aug', 'robust', '--label-smoothing', '0.2']),
        'ft_comb1_e9_rob_lr5': ('comb_1', 9, ['--init', str(BASELINE), '--lr', '5e-5', '--aug', 'robust']),
    },
    # E (r4): r3 plateaued at combined ~74.5 on one poles vs steer line. New levers, all on D's ls2 recipe
    # (control = the r3 ft_comb1_e9_rob_ls2 checkpoints, rescored in refs.csv):
    #   rob2  = robust aug + motion blur / hard shadows / resolution drop / colour mixing (robust_aug.v2_extra)
    #   kd    = distill mnv3_all on the clean frame while the student sees the augmented one (keep pole skill)
    #   kdr3  = same with the best r3 model as teacher (its clean answer, taught under corruption)
    #   cons  = consistency: the model's own clean prediction as the target for the augmented frame
    'E': {
        # Dropped after seed 0 (12:30): distilling from mnv3_all (weight 1 or 0.3, robust or robust2, own x1 or x2)
        # raises pole agreement (up to 72.7 clean, 69.7 unseen) but cuts steer_final to 66-74: ft_comb1_e9_rob_kd1,
        # ft_comb1_e9_rob2_kd1, ft_comb2_e9_rob2_kd1, ft_comb1_e9_rob2_kd03 (comb2 + 0.3 kept as the middle point).
        'ft_comb1_e9_rob2_ls2': ('comb_1', 9, FT + ['--aug', 'robust2', '--label-smoothing', '0.2']),
        'ft_comb1_e9_rob2_cons': ('comb_1', 9, FT + ['--aug', 'robust2', '--label-smoothing', '0.2',
                                                     '--consistency', '1']),
        'ft_comb1_e9_rob2_kdr3': ('comb_1', 9, FT + ['--aug', 'robust2', '--label-smoothing', '0.2',
                                                     '--distill', str(TEACHER_R3), '--distill-weight', '1']),
        'ft_comb2_e9_rob2_kd03': ('comb_2', 9, FT + ['--aug', 'robust2', '--label-smoothing', '0.2',
                                                     '--distill', str(BASELINE), '--distill-weight', '0.3']),
    },
    # F (r5, Dec 12 night): + another team's 52 demos (same room and goal box, new pole layouts / colours;
    # merge_demos.py --other). r4's best recipe (robust2 + consistency) on the bigger data; control = the r4
    # models rescored (refs.csv). Ranked by total4 = (clean + robust + unseen + other) / 4.
    'F': {
        'ft_oth1_e9_r2c': ('oth_1', 9, FT + R2C),
        'ft_oth1own2_e9_r2c': ('oth_own2', 9, FT + R2C),
        'ft_oth1_e6_r2c': ('oth_1', 6, FT + R2C),
        'ftr4_oth1_e4_r2c': ('oth_1', 4, ['--init', str(R4_BEST), '--lr', '5e-5'] + R2C),
    },
    # G (r5 folder, Dec 13 night): F found two leaders. Own x2 from mnv3_all = best total4 / steer_final;
    # continuing r4's best on the bigger data (ftr4) = best pole agreement ever (~71.5 clean, ~68.5 unseen).
    # Combine them (ftr4 on own x2) and tune ftr4's length / LR. ftr4_oth1_e4_r2c is carried over (its seeds
    # are done) so it can still win phase 2 and get the all-data finals.
    'G': {
        'ftr4_oth1_e4_r2c': ('oth_1', 4, ['--init', str(R4_BEST), '--lr', '5e-5'] + R2C),
        'ftr4_othown2_e4_r2c': ('oth_own2', 4, ['--init', str(R4_BEST), '--lr', '5e-5'] + R2C),
        'ftr4_othown2_e6_r2c': ('oth_own2', 6, ['--init', str(R4_BEST), '--lr', '5e-5'] + R2C),
        'ftr4_oth1_e6_r2c': ('oth_1', 6, ['--init', str(R4_BEST), '--lr', '5e-5'] + R2C),
        'ftr4_oth1_e4_lr1e4_r2c': ('oth_1', 4, ['--init', str(R4_BEST), '--lr', '1e-4'] + R2C),
    },
}


class Q:
    def __init__(self, a):
        self.a = a
        self.deadline = a.until_ts
        (OUT / 'logs').mkdir(parents=True, exist_ok=True)
        (OUT / 'done').mkdir(exist_ok=True)
        self.csv = OUT / 'scores.csv'
        self.recipes = dict(ROUNDS[a.round])
        self.dur = {}
        self.pending = None   # (Popen, run, ckpt): scoring runs next to the following training run

    def log(self, msg):
        line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')} round {self.a.round}] {msg}"
        print(line, flush=True)
        with open(OUT / 'queue.log', 'a') as f:
            f.write(line + '\n')

    def left_min(self):
        return (self.deadline - time.time()) / 60

    def run(self, cmd, logfile):
        with open(logfile, 'w') as f:
            return subprocess.call([str(c) for c in cmd], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)

    def scores(self):
        out = {}
        for f in (OUT / 'refs.csv', self.csv):
            if f.exists():
                out.update({r['run']: r for r in csv.DictReader(open(f))})
        return out

    def wait_score(self):
        if self.pending is None:
            return
        proc, run, fh = self.pending
        code = proc.wait()
        fh.close()
        self.pending = None
        r = self.scores().get(run)
        if code or not r:
            self.log(f"   scoring {run} FAILED (logs/score_{run}.log)")
        else:
            self.log(f"   {run}: clean {r['score']} (poles {r['side_poles']}, steer_final {r['steer_final']})  "
                     f"robust {r['robust']} (poles {r['robust_poles']})  combined {r['combined']}"
                     + (f"  unseen {r['unseen']} (poles {r['unseen_poles']})  total {r['total']}" if r.get('total') else '')
                + (f"  other {r['other']} (poles {r['other_poles']}, steer_final {r['other_steer']})  total4 {r['total4']}"
                   if r.get('total4') else ''))

    def score(self, ckpt, run, wait=False):
        if run in self.scores():
            return
        self.wait_score()          # at most one scoring process at a time
        fh = open(OUT / 'logs' / f'score_{run}.log', 'w')
        proc = subprocess.Popen([PY, 'ai_outputs/score_robust.py', str(ckpt), '--csv', str(self.csv)], cwd=ROOT,
                                stdout=fh, stderr=subprocess.STDOUT)
        self.pending = (proc, run, fh)
        if wait:
            self.wait_score()

    def build(self, names):
        for d in sorted(names):
            self.log(f"data: train_data/{d}")
            if self.run([PY, 'ai_outputs/merge_demos.py', '--out', f'train_data/{d}'] + MERGE[d],
                        OUT / 'logs' / f'merge_{d}.log'):
                sys.exit(f"merge failed for {d}")

    def train(self, name, seed, limit_min=0.0):
        data, epochs, extra = self.recipes[name]
        run = f'{name}_s{seed}'
        ckpt = ROOT / 'checkpoints' / f'{PREFIX}__{run}.pt'
        if (OUT / 'done' / run).exists():
            self.score(ckpt, run)
            return
        est = self.dur.get(name, 0) * 1.1 + 0.5
        if self.left_min() - est < limit_min:
            self.log(f"skip {run}: ~{est:.0f} min would pass the deadline")
            return
        self.log(f"train {run}: {data}, {epochs} epochs, "
                 f"{' '.join(extra).replace(str(BASELINE), 'mnv3_all').replace(str(TEACHER_R3), 'r3_best').replace(str(R4_BEST), 'r4_best')}")
        t = time.time()
        cmd = [PY, 'ai_outputs/train.py', '--data', f'train_data/{data}', '--arch', 'mobilenet_v3_small',
               '--mode', 'classify', '--train-all', '--epochs', epochs, '--seed', seed, '--name', f'{PREFIX}__{run}',
               '--device', 'cuda', '--num-workers', self.a.num_workers] + extra
        if self.run(cmd, OUT / 'logs' / f'{run}.log'):
            self.log(f"   {run} FAILED (logs/{run}.log)")
            return
        (OUT / 'done' / run).write_text(time.strftime('%Y-%m-%d %H:%M:%S'))
        self.dur[name] = (time.time() - t) / 60
        self.log(f"   {run} trained in {self.dur[name]:.1f} min")
        self.score(ckpt, run)

    def ranking(self):
        sc = self.scores()
        base = sc.get('mnv3_all')
        pole_min = float(base['side_poles']) - POLE_TOLERANCE if base else -1
        self.rpole_min = float(base['robust_poles']) - ROBUST_POLE_TOLERANCE if base else -1
        by = defaultdict(list)
        for run, r in sc.items():
            if run != 'mnv3_all' and '_s' in run and 'alldata' not in run:
                by[run.rsplit('_s', 1)[0]].append(r)
        rows = []
        for rec, rs in by.items():
            m = lambda k: sum(float(x[k]) for x in rs) / len(rs)
            mu = lambda k: (sum(float(x[k]) for x in rs if x.get(k)) / max(1, sum(1 for x in rs if x.get(k))))
            rows.append(dict(recipe=rec, n=len(rs), combined=m('combined'), score=m('score'), robust=m('robust'),
                             unseen=mu('unseen'), unseen_poles=mu('unseen_poles'), total=mu('total'),
                             other=mu('other'), other_poles=mu('other_poles'), other_steer=mu('other_steer'),
                             total4=mu('total4'),
                             poles=m('side_poles'), robust_poles=m('robust_poles'), steer_final=m('steer_final'),
                             robust_steer=m('robust_steer'),
                             eligible=m('side_poles') >= pole_min and m('robust_poles') >= self.rpole_min))
        rows.sort(key=lambda r: (r['eligible'], r[RANK]), reverse=True)
        return rows, base, pole_min

    def summary(self, copied=()):
        rows, base, pole_min = self.ranking()
        sc = self.scores()
        sys.path.insert(0, str(ROOT / 'ai_outputs'))
        from robust_aug import PERTURBATIONS
        NAMES = list(PERTURBATIONS)
        L = [f"# Robustness rounds ({PREFIX}): Zenbook, Dec 12 2026", "",
             *([f"Ranked by total = (clean + robust + unseen) / 3; unseen = mean score under 6 corruptions no training "
                "augmentation produces (jpeg, pixelate, flare, stripes, tint, fog; `ai_outputs/unseen_corrupt.py`). "
                "r3 reference runs were rescored on them (`refs.csv`).", ""] if RANK in ('total', 'total4') else []),
             *([f"total4 = (clean + robust + unseen + other) / 4; other = score on 6 held-out demos of another team "
                "(train_data/heldout_other: trials 5 15 24 40 50 57; same room and goal box, other pole layouts and "
                "colours). Earlier models rescored in `refs.csv`.", ""] if RANK == 'total4' else []),
             f"Updated {time.strftime('%Y-%m-%d %H:%M')}. Held-out own demos 8 19 30 41, flight path (mask, smooth 0.7). "
             "clean = score on the held-out demos as recorded; robust = mean score under 7 fixed corruptions "
             f"({', '.join(NAMES)}; `ai_outputs/robust_aug.py`); combined = (clean + robust) / 2. Eligible = mean clean "
             f"pole agreement >= {pole_min:.1f} (mnv3_all - {POLE_TOLERANCE}) and mean robust pole agreement >= "
             f"{self.rpole_min:.1f} (mnv3_all - {ROBUST_POLE_TOLERANCE}).", ""]
        if base:
            L += [f"Baseline `mnv3_all.pt`: clean {base['score']} (poles {base['side_poles']}, steer_final "
                  f"{base['steer_final']}), robust {base['robust']} (poles {base['robust_poles']}), combined {base['combined']}"
                  + (f", unseen {base['unseen']} (poles {base['unseen_poles']}), total {base['total']}" if base.get('total') else '')
                  + "; "
                  + ', '.join(f"{n} {base[n]}" for n in NAMES), ""]
        L += ["## Recipes (mean over seeds)", "",
              "| recipe | runs | " + ("total4 | other | other poles | other steer_final | " if RANK == 'total4' else '')
              + ("total | unseen | unseen poles | " if RANK in ('total', 'total4') else '')
              + "combined | clean | robust | poles | robust poles | steer_final | robust steer | eligible |",
              "|---|---|" + ("---|---|---|---|" if RANK == 'total4' else '')
              + ("---|---|---|" if RANK in ('total', 'total4') else '') + "---|---|---|---|---|---|---|---|"]
        L += [f"| {r['recipe']} | {r['n']} | "
              + (f"{r['total4']:.1f} | {r['other']:.1f} | {r['other_poles']:.1f} | {r['other_steer']:.1f} | "
                 if RANK == 'total4' else '')
              + (f"{r['total']:.1f} | {r['unseen']:.1f} | {r['unseen_poles']:.1f} | " if RANK in ('total', 'total4') else '')
              + f"{r['combined']:.1f} | {r['score']:.1f} | {r['robust']:.1f} | {r['poles']:.1f} | "
              f"{r['robust_poles']:.1f} | {r['steer_final']:.1f} | {r['robust_steer']:.1f} | "
              f"{'yes' if r['eligible'] else 'no'} |" for r in rows]
        if RANK in ('total', 'total4'):
            from unseen_corrupt import UNSEEN
            NAMES = NAMES + [f'u_{n}' for n in UNSEEN]
        runs = sorted(((float(r[RANK]), k, r) for k, r in sc.items()
                       if k != 'mnv3_all' and 'alldata' not in k and r.get(RANK)), reverse=True)[:12]
        L += ["", "## Best runs", "", f"| run | {RANK} | clean | robust | poles | robust poles | " + ' | '.join(NAMES) + " |",
              "|---|---|---|---|---|---|" + "---|" * len(NAMES)]
        L += [f"| {k} | {r[RANK]} | {r['score']} | {r['robust']} | {r['side_poles']} | {r['robust_poles']} | "
              + ' | '.join(r[n] for n in NAMES) + " |" for _, k, r in runs]
        ad = [(k, r) for k, r in sc.items() if 'alldata' in k]
        if ad:
            L += ["", "All-data finals (trained on the held-out demos too, so their clean score is not fair; the "
                  "robust score still says something about the corruptions):", ""]
            L += [f"- {k}: clean {r['score']}, robust {r['robust']}"
                  + (f", unseen {r['unseen']}" if r.get('unseen') else '') for k, r in ad]
        if copied:
            L += ["", "## Copied to models/", ""] + [f"- `models/{c}`" for c in copied]
        (OUT / 'SUMMARY.md').write_text('\n'.join(L) + '\n')

    def go(self):
        a = self.a
        self.log(f"=== start, deadline {dt.datetime.fromtimestamp(self.deadline):%H:%M}, recipes {list(self.recipes)} ===")
        need = {v[0] for v in self.recipes.values()}
        self.build(need - set(a.skip_build))
        self.score(BASELINE, 'mnv3_all', wait=True)
        names = list(self.recipes)
        reserve = a.final_all * a.final_min
        for seed in range(a.seeds):
            for n in names:
                self.train(n, seed, limit_min=reserve)
        self.wait_score()
        self.summary()
        rows, _, _ = self.ranking()
        mine = [r for r in rows if r['recipe'] in self.recipes]
        elig = [r for r in mine if r['eligible']] or mine
        if not elig:
            return
        best, second = elig[0]['recipe'], (elig[1]['recipe'] if len(elig) > 1 else elig[0]['recipe'])
        self.log(f"phase 2: {best} (and {second})")
        for i, seed in enumerate(range(10, 400)):
            name = second if i % 3 == 2 else best
            if self.left_min() - (self.dur.get(name, 0) * 1.1 + 0.5) < reserve:
                break
            self.train(name, seed, limit_min=reserve)
            self.summary()
        alldata = []
        if a.final_all:
            data, epochs, extra = self.recipes[best]
            d_all = data + '_all'
            MERGE[d_all] = MERGE[data] + ['--holdout'] + (['--other-holdout'] if '--other' in MERGE[data] else [])
            self.build([d_all])
            self.recipes[best + '_alldata'] = (d_all, epochs, extra)
            self.dur[best + '_alldata'] = self.dur.get(best, 0)
            for seed in range(20, 20 + a.final_all):
                self.train(best + '_alldata', seed, limit_min=-10)
                if (ROOT / 'checkpoints' / f'{PREFIX}__{best}_alldata_s{seed}.pt').exists():
                    alldata.append(f'{best}_alldata_s{seed}')
        self.wait_score()
        copied = []
        if a.copy:
            sc = self.scores()
            rows, _, pole_min = self.ranking()
            ok = {r['recipe'] for r in rows if r['eligible']}
            mine_names = set(self.recipes)
            top = sorted(((float(r[RANK]), k) for k, r in sc.items()
                          if k.rsplit('_s', 1)[0] in ok and k.rsplit('_s', 1)[0] in mine_names and r.get(RANK)
                          and float(r['side_poles']) >= pole_min
                          and float(r['robust_poles']) >= self.rpole_min), reverse=True)[:3]
            for k in [k for _, k in top] + alldata:
                src = ROOT / 'checkpoints' / f'{PREFIX}__{k}.pt'
                if src.exists():
                    shutil.copy2(src, ROOT / 'models' / f'{PREFIX}__{k}.pt')
                    copied.append(f'{PREFIX}__{k}.pt')
        self.summary(copied)
        self.log(f"=== round {a.round} done. models/: {copied} ===")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--round', required=True, choices=sorted(ROUNDS))
    p.add_argument('--until', required=True, help='HH:MM (local, next occurrence): stop starting runs before this')
    p.add_argument('--final-all', type=int, default=0)
    p.add_argument('--copy', action='store_true', help='copy the top runs to models/ at the end')
    p.add_argument('--num-workers', type=int, default=12)
    p.add_argument('--skip-build', nargs='*', default=[], help='data folders that are already built')
    p.add_argument('--seeds', type=int, default=3, help='phase 1 seeds per recipe')
    p.add_argument('--out', default='r3', help='results folder under training_results/ and checkpoint prefix')
    p.add_argument('--rank', default=None, choices=['combined', 'total', 'total4'],
                   help='default: combined for r3, total for r4, total4 for r5+')
    p.add_argument('--final-min', type=float, default=8.0, help='minutes kept per --final-all run')
    a = p.parse_args()
    global OUT, PREFIX, RANK
    OUT, PREFIX = ROOT / 'training_results' / a.out, a.out
    RANK = a.rank or {'r3': 'combined', 'r4': 'total'}.get(a.out, 'total4')
    sys.path.insert(0, str(ROOT / 'ai_outputs'))
    now = dt.datetime.now()
    h, m = map(int, a.until.split(':'))
    t = now.replace(hour=h, minute=m, second=0, microsecond=0)
    if t <= now:
        t += dt.timedelta(days=1)
    a.until_ts = t.timestamp()
    Q(a).go()


if __name__ == '__main__':
    main()
