"""Figures for the demo-day slides (slides.tex), from the tracked flight logs and recorded results.

    python ai_outputs/presentation/make_figures.py      (writes ai_outputs/presentation/fig_*.pdf)
"""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
FL = ROOT / 'flight_logs'
GOAL, MISS, GREY, BLUE, ORANGE = '#1a9850', '#d73027', '#9e9e9e', '#2c7fb8', '#e08214'
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False,
                     'font.family': 'DejaVu Sans'})

rows = list(csv.DictReader(open(FL / 'flights.csv', encoding='utf-8')))


def valid(r):
    res = r['result']
    return res and 'INVALID' not in res and 'no takeoff' not in res


def session(day, ck):
    return [r for r in rows if r['run'].startswith('run_' + day) and r['ckpt'].startswith(ck) and valid(r)]


THROUGH = 2.5   # m forward: past every pole (full credit); landing in the box is a bonus

base = session('20261210', 'mnv3_all.pt')
r3 = session('20261212', 'r3__') + session('20261213', 'r3__') + session('20261213', 'r8__')   # final models r3 + r8

# top-down paths: Dec 10 staff-only model (one layout) vs every r3 / r8 flight (Dec 12-13, 20+ layouts)
fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.3), sharey=True)
titles = [f'Staff demos only, Dec 10 ({len(base)} flights, 1 layout)',
          f'r3 + r8, Dec 12-13 ({len(r3)} flights, 20+ layouts)']
for ax, rs, title in zip(axes, [base, r3], titles):
    ax.axvspan(THROUGH, 3.3, color='#e8f5e9', zorder=0)
    ax.text(THROUGH + 0.03, 1.27, 'made it through', fontsize=8.5, va='top', color='#2e7d32')
    for r in rs:
        log = json.load(open(FL / r['run'] / 'data_log.json'))
        x = [e['state']['x'] for e in log]; y = [e['state']['y'] for e in log]
        c = GOAL if 'GOAL' in r['result'] else (BLUE if float(r['x_travelled']) >= THROUGH else MISS)
        ax.plot(x, y, color=c, lw=1.2, alpha=0.75)
        ax.plot(x[-1], y[-1], 'o', color=c, ms=4.5)
    ax.set_title(title, fontsize=10.5)
    ax.set_xlabel('forward x (m)'); ax.set_xlim(-0.1, 3.3); ax.set_ylim(-1.3, 1.3)
axes[0].set_ylabel('sideways y (m, + = left)')
for c, lab in [(GOAL, 'through, in box'), (BLUE, 'through, outside box'), (MISS, 'stuck before the end')]:
    axes[1].plot([], [], color=c, lw=2, label=lab)
axes[1].legend(loc='lower left', fontsize=8, frameon=True, framealpha=0.9)
fig.tight_layout(); fig.savefig(OUT / 'fig_paths.pdf'); plt.close(fig)

# held-out score: net correct turns (% of the pilot's turns matched minus % turned the wrong way), mean over
# 4 held-out sets x 7 conditions (clean + 6 image changes), flight settings; training_results/r12/SUMMARY.md
held = [('r3', 50.0, GREY), ('r8', 53.1, BLUE), ('r12\n(base of final)', 56.8, GOAL)]
fig, ax = plt.subplots(figsize=(4.0, 3.0))
for i, (n, v, c) in enumerate(held):
    ax.bar(i, v, color=c, width=0.6); ax.text(i, v + 1, f'{v:.1f}', ha='center', fontsize=10)
ax.set_xticks(range(len(held)), [h[0] for h in held], fontsize=10)
ax.set_ylabel('held-out score'); ax.set_ylim(0, 65)
ax.set_title('Demos the model never saw', fontsize=10.5)
fig.tight_layout(); fig.savefig(OUT / 'fig_heldout.pdf'); plt.close(fig)
print('wrote', *sorted(p.name for p in OUT.glob('fig_*.pdf')))
for name, rs in [('staff-only Dec 10', base), ('r3 + r8 Dec 12-13', r3)]:
    print(name, len(rs), 'flights,', sum(float(r['x_travelled']) >= THROUGH for r in rs), 'through,',
          sum('GOAL' in r['result'] for r in rs), 'in box')
