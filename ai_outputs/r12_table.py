"""Compact table for r12 decisions: per model (or recipe = name without _sNN, mean over seeds), per test set:
clean net correct turns (flight settings), worst perturbation drop among dark/bright/hue/chswap, mean over all 7
conditions, wrong-way, hover prediction %. Usage: python ai_outputs/r12_table.py DIR [DIR ...] [--recipes]"""
import csv, json, re, sys
from collections import defaultdict
from pathlib import Path
dirs = [a for a in sys.argv[1:] if not a.startswith('--')]
recipes = '--recipes' in sys.argv
rows, det = [], {}
for d in dirs:
    rows += list(csv.DictReader(open(Path(d) / 'results.csv')))
    det.update(json.loads((Path(d) / 'details.json').read_text()))
key = (lambda c: re.sub(r'_s\d+$', '', c)) if recipes else (lambda c: c)
A = defaultdict(list)
for r in rows:
    s = r['set'].replace('\\', '/').split('/')[-1]
    n = float(r['turn_same_flt']) - float(r['wrong_way_flt'])
    A[(key(r['ckpt']), s, r['condition'])].append(n)
    if r['condition'] == 'clean':
        A[(key(r['ckpt']), s, 'wr')].append(float(r['wrong_way_flt']))
        dd = det.get(f"{r['ckpt']}|{r['set']}|clean")
        if dd: A[(key(r['ckpt']), s, 'hov')].append(dd['pred_dist'][1])
m = lambda v: sum(v) / len(v) if v else float('nan')
names = list(dict.fromkeys(k[0] for k in A))
sets = [s for s in ['heldout', 'heldout_other', 'heldout_third', 'heldout_expert'] if any(k[1] == s for k in A)]
conds = ['dark', 'bright', 'hue', 'chswap', 'static', 'scanline']
w = max(len(n) for n in names) + 1
print(f"{'model':{w}s}" + ''.join(f" | {s[8:] or 'own':>6s} clean worst  all7  wr hov" for s in sets) + " | mean clean  mean all7")
for n in names:
    line, cl, al = f"{n:{w}s}", [], []
    for s in sets:
        c = m(A[(n, s, 'clean')]); worst = min(m(A[(n, s, k)]) - c for k in conds[:4]); a7 = m([m(A[(n, s, k)]) for k in ['clean'] + conds])
        cl.append(c); al.append(a7)
        line += f" | {c:12.1f} {worst:+5.1f} {a7:5.1f} {m(A[(n, s, 'wr')]):3.1f} {m(A[(n, s, 'hov')]):3.0f}"
    print(line + f" | {m(cl):10.1f} {m(al):9.1f}")
