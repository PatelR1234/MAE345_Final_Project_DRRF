"""Unattended overnight training queue for one machine: build data, train, score, pick, train more seeds.

    python ai_outputs/training_queue.py --machine m3mac          # this Mac (M3 Pro, mps)
    python ai_outputs/training_queue.py --machine asuszenbook    # ASUS Zenbook (i9 + RTX 4070, cuda)
    python ai_outputs/training_queue.py --machine m3mac --dry-run   # print the plan only

The plan per machine: ai_outputs/TRAINING_PLAN_m3mac.md, ai_outputs/TRAINING_PLAN_asuszenbook.md.

Phase 1 (until --phase1-hours) trains each recipe of the machine with seeds 0, 1, 2 and scores every run on
the held-out own demos (score_heldout.py: flight path, mask, --smooth 0.7). The asuszenbook adds a 12-epoch
version of its best repeat factor. Phase 2 ranks the recipes (mean score over seeds; a recipe whose pole
steering is more than 3 points below models/mnv3_all.pt is not eligible), then trains new seeds (10, 11, ...)
of the best recipe and, every third run, the runner-up, until --hours. A run that would not finish in time
(judged by how long that recipe took before) is skipped. The 3 best-scoring checkpoints (pole steering
within tolerance) are copied to models/<machine>__<run>.pt. The held-out demos stay out of every run, so
every checkpoint can be compared on them.

Everything is resumable: a finished run (training_results/<machine>/done/<run>) is skipped when the
queue is started again; the clock restarts then, so pass the hours that are left (--hours 4 --phase1-hours 2). Outputs in training_results/<machine>/:
  queue.log            what ran, when, how long
  logs/<run>.log       full train.py output per run
  scores.csv           one row per scored checkpoint (incl. the mnv3_all baseline)
  SUMMARY.md           recipes ranked, best runs, which checkpoints went to models/
Checkpoints: checkpoints/<machine>__<run>.pt (not in git); the chosen ones: models/ (in git).
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import csv
import shutil
import subprocess
import time
from collections import defaultdict

BASELINE = ROOT / 'models' / 'mnv3_all.pt'
PY = sys.executable

# Data folders (merge_demos.py). own demos 8 19 30 41 are held out of all of them.
DATA = {
    'own_1': ['--staff', 'none'],
    'comb_1': ['--own-repeat', '1'],
    'comb_2': ['--own-repeat', '2'],
    'comb_3': ['--own-repeat', '3'],
    'comb_5': ['--own-repeat', '5'],
}

# Recipes: data folder, epochs, fine-tune from mnv3_all.pt or not, learning rate.
FT = dict(init=True, lr=1e-4)         # fine-tune: start from the model that already flies
SCRATCH = dict(init=False, lr=3e-4)   # mnv3_all's own recipe (ImageNet start), on the new data
RECIPES = {
    'm3mac': {
        'ft_own_e2': dict(data='own_1', epochs=2, **FT),
        'ft_own_e4': dict(data='own_1', epochs=4, **FT),
        'ft_own_e8': dict(data='own_1', epochs=8, **FT),
        'ft_comb1_e3': dict(data='comb_1', epochs=3, **FT),
        'ft_comb1_e6': dict(data='comb_1', epochs=6, **FT),
        'ft_comb3_e3': dict(data='comb_3', epochs=3, **FT),
        'scratch_comb1_e7': dict(data='comb_1', epochs=7, **SCRATCH),
    },
    'asuszenbook': {
        'scratch_comb1_e7': dict(data='comb_1', epochs=7, **SCRATCH),
        'scratch_comb3_e7': dict(data='comb_3', epochs=7, **SCRATCH),
        'scratch_comb5_e7': dict(data='comb_5', epochs=7, **SCRATCH),
        # + scratch_comb<best>_e12 after the three above (added at run time)
        'ft_comb3_e3': dict(data='comb_3', epochs=3, **FT),
    },
    # Round 2 (Dec 11 afternoon). Own-demo weight trades pole steering for steering onto the box:
    # Mac ft_comb1 = poles 68-69 / steer_final 71-73 (eligible); ft_comb3 = 65 / 76; scratch = 60-62 / 81.
    # So: the untried middle (own x2), a longer x1 fine-tune, and a gentler x3 fine-tune.
    'asuszenbook_r2': {
        'ft_comb2_e3': dict(data='comb_2', epochs=3, **FT),
        'ft_comb2_e6': dict(data='comb_2', epochs=6, **FT),
        'ft_comb1_e10': dict(data='comb_1', epochs=10, **FT),
        'ft_comb3_e3_lr5e-5': dict(data='comb_3', epochs=3, init=True, lr=5e-5),
    },
}
DEVICE = {'m3mac': 'mps', 'asuszenbook': 'cuda', 'asuszenbook_r2': 'cuda'}
PHASE1_SEEDS = [0, 1, 2]           # every recipe gets these (round-robin), as long as phase 1 time lasts
FINAL_SEEDS = list(range(10, 200)) # phase 2: best / runner-up recipes alternate (2:1) until the budget is used
POLE_TOLERANCE = 3.0     # points of pole-section steering a recipe may lose vs mnv3_all
N_TO_MODELS = 3          # best checkpoints copied to models/


class Queue:
    def __init__(self, args):
        self.args = args
        self.m = args.machine
        self.out = ROOT / 'training_results' / self.m
        (self.out / 'logs').mkdir(parents=True, exist_ok=True)
        (self.out / 'done').mkdir(exist_ok=True)
        self.scores_csv = self.out / 'scores.csv'
        self.t0 = time.time()
        self.recipes = dict(RECIPES[self.m])
        self.dur = {}   # recipe -> minutes its last run took (to skip runs that would overrun the budget)

    # --------------------------------------------------------------- helpers
    def log(self, msg):
        line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')} +{(time.time() - self.t0) / 3600:.2f} h] {msg}"
        print(line, flush=True)
        if not self.args.dry_run:
            with open(self.out / 'queue.log', 'a') as f:
                f.write(line + '\n')

    def hours(self):
        return (time.time() - self.t0) / 3600

    def run(self, cmd, logfile):
        if self.args.dry_run:
            print('   $ ' + ' '.join(str(c) for c in cmd))
            return 0
        with open(logfile, 'w') as f:
            return subprocess.call([str(c) for c in cmd], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)

    def ckpt(self, run):
        return ROOT / 'checkpoints' / f'{self.m}__{run}.pt'

    def scores(self):
        if not self.scores_csv.exists():
            return {}
        return {Path(r['ckpt']).stem.split('__', 1)[-1] if '__' in Path(r['ckpt']).stem else Path(r['ckpt']).stem: r
                for r in csv.DictReader(open(self.scores_csv))}

    # ------------------------------------------------------------------ steps
    def build_data(self):
        needed = {r['data'] for r in self.recipes.values()}
        if self.m == 'asuszenbook':
            needed |= {'comb_1', 'comb_3', 'comb_5'}     # the 12-epoch run picks one of them later
        needed = sorted(needed)
        for name in needed:
            self.log(f"data: train_data/{name}")
            code = self.run([PY, 'ai_outputs/merge_demos.py', '--out', f'train_data/{name}'] + DATA[name],
                            self.out / 'logs' / f'merge_{name}.log')
            if code:
                sys.exit(f"merge_demos.py failed for {name}: see {self.out / 'logs' / f'merge_{name}.log'}")

    def score(self, path, run):
        if run in self.scores() and not self.args.dry_run:
            return
        code = self.run([PY, 'ai_outputs/score_heldout.py', path, '--csv', self.scores_csv],
                        self.out / 'logs' / f'score_{run}.log')
        if code:
            self.log(f"   scoring {run} FAILED (see logs/score_{run}.log)")

    def fits(self, recipe_name, limit_h):
        """True if a run of this recipe should finish before limit_h (unknown duration: assume it does)."""
        return self.hours() + self.dur.get(recipe_name, 0) / 60 * 1.1 <= limit_h

    def train(self, recipe_name, seed, limit_h=None):
        r = self.recipes[recipe_name]
        run = f'{recipe_name}_s{seed}'
        if (self.out / 'done' / run).exists():
            self.score(self.ckpt(run), run)
            return
        if limit_h is not None and not self.fits(recipe_name, limit_h):
            self.log(f"skip {run}: would not finish before {limit_h:.1f} h")
            return
        self.log(f"train {run}: data {r['data']}, {r['epochs']} epochs, "
                 f"{'fine-tune mnv3_all' if r['init'] else 'from ImageNet'}, lr {r['lr']}")
        cmd = [PY, 'ai_outputs/train.py', '--data', f"train_data/{r['data']}", '--arch', 'mobilenet_v3_small',
               '--mode', 'classify', '--train-all', '--epochs', r['epochs'], '--lr', r['lr'], '--seed', seed,
               '--name', f'{self.m}__{run}', '--device', self.args.device, '--num-workers', self.args.num_workers]
        if r['init']:
            cmd += ['--init', BASELINE]
        t = time.time()
        code = self.run(cmd, self.out / 'logs' / f'{run}.log')
        if code:
            self.log(f"   {run} FAILED (exit {code}), see logs/{run}.log; continuing")
            return
        if not self.args.dry_run:
            (self.out / 'done' / run).write_text(time.strftime('%Y-%m-%d %H:%M:%S'))
        self.dur[recipe_name] = (time.time() - t) / 60
        self.log(f"   {run} trained in {self.dur[recipe_name]:.1f} min")
        self.score(self.ckpt(run), run)
        s = self.scores().get(run)
        if s:
            self.log(f"   {run}: side {s['side']}  poles {s['side_poles']}  steer_final {s['steer_final']}  "
                     f"score {s['score']}")

    def ranking(self):
        sc = self.scores()
        base = sc.get('mnv3_all')
        pole_min = float(base['side_poles']) - POLE_TOLERANCE if base else -1
        by = defaultdict(list)
        for run, r in sc.items():
            if run == 'mnv3_all' or '_s' not in run or 'alldata' in run:
                continue
            by[run.rsplit('_s', 1)[0]].append(r)
        rows = []
        for recipe, rs in by.items():
            mean = lambda k: sum(float(x[k]) for x in rs) / len(rs)
            rows.append(dict(recipe=recipe, n=len(rs), score=mean('score'), side=mean('side'),
                             poles=mean('side_poles'), steer_final=mean('steer_final'),
                             eligible=mean('side_poles') >= pole_min))
        rows.sort(key=lambda r: (r['eligible'], r['score']), reverse=True)
        return rows, base

    def write_summary(self, copied=()):
        rows, base = self.ranking()
        sc = self.scores()
        runs = sorted(((float(r['score']), run, r) for run, r in sc.items()
                       if run != 'mnv3_all' and 'alldata' not in run), reverse=True)
        L = [f"# Training results: {self.m}", "",
             f"Updated {time.strftime('%Y-%m-%d %H:%M')}, {self.hours():.1f} h into the queue. "
             "Scores on held-out own demos 8 19 30 41 (`score_heldout.py`, flight path, smooth 0.7). "
             "score = (side + steer_final) / 2; steer_final = on the final straight, how often the policy "
             "steers the way the pilot did when the pilot steered.", ""]
        if base:
            L += [f"Baseline `models/mnv3_all.pt`: side {base['side']}, poles {base['side_poles']}, "
                  f"steer_final {base['steer_final']}, score {base['score']}.", ""]
        L += ["## Recipes (mean over seeds)", "", "| recipe | runs | score | side | poles | steer_final | eligible |",
              "|---|---|---|---|---|---|---|"]
        L += [f"| {r['recipe']} | {r['n']} | {r['score']:.1f} | {r['side']:.1f} | {r['poles']:.1f} | "
              f"{r['steer_final']:.1f} | {'yes' if r['eligible'] else 'no (poles)'} |" for r in rows]
        L += ["", "## Best runs", "", "| run | score | side | poles | steer_final |", "|---|---|---|---|---|"]
        L += [f"| {run} | {r['score']} | {r['side']} | {r['side_poles']} | {r['steer_final']} |"
              for _, run, r in runs[:10]]
        ad = [(run, r) for run, r in sc.items() if 'alldata' in run]
        if ad:
            L += ["", "## All-data finals (best recipe retrained with the held-out demos too)", "",
                  "Held-out scores below are NOT fair (these models trained on those demos); only flights compare them.", ""]
            L += [f"- {run}: score {r['score']}, steer_final {r['steer_final']}" for run, r in ad]
        if copied:
            L += ["", "## Copied to models/ (fly these)", ""] + [f"- `models/{p}`" for p in copied]
        (self.out / 'SUMMARY.md').write_text('\n'.join(L) + '\n')

    # ------------------------------------------------------------------- main
    def go(self):
        a = self.args
        self.log(f"=== {self.m}: device {a.device}, budget {a.hours} h (phase 1 until {a.phase1_hours} h) ===")
        self.build_data()
        self.score(BASELINE, 'mnv3_all')

        # Phase 1: every recipe x seeds 0..2, round-robin over seeds so a cut-off still covers all recipes
        names = list(self.recipes)
        for seed in PHASE1_SEEDS:
            for name in names:
                self.train(name, seed, limit_h=a.phase1_hours)
        if self.m == 'asuszenbook':   # longer training of the best repeat factor
            rows, _ = self.ranking()
            reps = [r for r in rows if r['recipe'].startswith('scratch_comb') and r['recipe'].endswith('_e7')]
            best_rep = reps[0]['recipe'].split('_')[1] if reps else 'comb3'
            name = f'scratch_{best_rep}_e12'
            self.recipes[name] = dict(data=best_rep.replace('comb', 'comb_'), epochs=12, **SCRATCH)
            e7 = f'scratch_{best_rep}_e7'
            if e7 in self.dur:
                self.dur[name] = self.dur[e7] * 12 / 7
            for seed in PHASE1_SEEDS[:2]:
                self.train(name, seed, limit_h=a.phase1_hours)
        self.write_summary()

        # Phase 2: more seeds, best recipe twice for each runner-up run, until the budget is used
        rows, _ = self.ranking()
        eligible = [r for r in rows if r['eligible']] or rows
        if not eligible and not a.dry_run:
            self.log("no scored recipes; stopping")
            return
        best = eligible[0]['recipe'] if eligible else names[0]
        second = eligible[1]['recipe'] if len(eligible) > 1 else best
        # time kept back for the all-data runs at the end
        reserve = a.final_all * self.dur.get(best, 0) / 60 * 1.15 + (0.05 if a.final_all else 0)
        end2 = a.hours - reserve
        self.log(f"phase 2: {best} (and {second}) with seeds from {FINAL_SEEDS[0]} until {end2:.2f} h"
                 + (f" (then {a.final_all} all-data runs of {best})" if a.final_all else ""))
        for i, seed in enumerate(FINAL_SEEDS):
            if not (self.fits(best, end2) or self.fits(second, end2)):
                self.log("phase 2 time used up")
                break
            if self.args.dry_run and i >= 3:
                print("   ... (repeats until the time budget)")
                break
            self.train(second if i % 3 == 2 else best, seed, limit_h=end2)
            self.write_summary()

        # All-data finals: the best recipe once more, now with the held-out demos in training too.
        # Their held-out scores are NOT fair (they trained on those demos): flights decide.
        alldata = []
        if a.final_all:
            r = self.recipes[best]
            data_all = r['data'] + '_all'
            self.log(f"all-data: train_data/{data_all} (held-out demos included)")
            self.run([PY, 'ai_outputs/merge_demos.py', '--out', f'train_data/{data_all}', '--holdout']
                     + DATA[r['data']], self.out / 'logs' / f'merge_{data_all}.log')
            name = f'{best}_alldata'
            self.recipes[name] = dict(r, data=data_all)
            if best in self.dur:
                self.dur[name] = self.dur[best]
            for seed in range(20, 20 + a.final_all):
                self.train(name, seed, limit_h=a.hours + 0.25)
                if self.ckpt(f'{name}_s{seed}').exists():
                    alldata.append(f'{name}_s{seed}')

        # Copy the best runs to models/ (only runs whose pole steering is within tolerance of mnv3_all)
        sc = self.scores()
        base = sc.get('mnv3_all')
        pole_min = float(base['side_poles']) - POLE_TOLERANCE if base else -1
        ranked = sorted(((float(r['score']), run) for run, r in sc.items()
                         if run != 'mnv3_all' and 'alldata' not in run and float(r['side_poles']) >= pole_min),
                        reverse=True)
        copied = []
        for _, run in ranked[:N_TO_MODELS]:
            src = self.ckpt(run)
            if src.exists() and not a.dry_run:
                dst = ROOT / 'models' / f'{self.m}__{run}.pt'
                shutil.copy2(src, dst)
                copied.append(dst.name)
        for run in alldata:
            if not a.dry_run:
                dst = ROOT / 'models' / f'{self.m}__{run}.pt'
                shutil.copy2(self.ckpt(run), dst)
                copied.append(dst.name)
        if not a.dry_run:
            self.write_summary(copied)
        self.log(f"=== done in {self.hours():.1f} h. models/: {copied}. See {self.out / 'SUMMARY.md'} ===")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--machine', required=True, choices=sorted(RECIPES))
    p.add_argument('--device', help='default: mps on m3mac, cuda on asuszenbook')
    p.add_argument('--hours', type=float, default=7.5, help='stop starting runs after this')
    p.add_argument('--phase1-hours', type=float, default=5.0)
    p.add_argument('--final-all', type=int, default=0,
                   help='at the end, retrain the best recipe N times with the held-out demos included (all data)')
    p.add_argument('--num-workers', type=int, default=4, help='DataLoader workers (0 if Windows complains)')
    p.add_argument('--dry-run', action='store_true', help='print the commands only')
    args = p.parse_args()
    args.device = args.device or DEVICE[args.machine]
    Queue(args).go()


if __name__ == '__main__':
    main()
