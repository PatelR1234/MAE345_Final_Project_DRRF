"""Fast evaluation flights from your own Terminal, with no one else in the loop.

    conda activate mae345
    python ai_outputs/eval_loop.py

Each round: type a model number (Enter = same as last), the drone flies with fly_policy.py, then type what you
saw (Enter = nothing). One row per flight goes to flight_logs/eval_<date>.csv. No --record: no frames are saved,
nothing is collected for training. Takeoff is refused below --min-volts. In this Terminal 'l' lands and 'esc' cuts
the motors (fly_policy's keys), as long as the Terminal has Input Monitoring.
"""
import argparse
import csv
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MODELS = {
    1: 'r14__soup_r12x4.pt',
    2: 'r12__scr_b21t3_e12_alldata_s20.pt',
    3: 'r10__ftr3_exp2_e4_alldata_s21.pt',
    4: 'r11__ftr8_exp2thr_both_e4_alldata_s21.pt',
    5: 'r3__ft_comb1_e9_rob_ls2_alldata_s21.pt',
    6: 'r8__ft_comb1thr_e9_rob_ls2_s1.pt',
    # Dec 14 evening retrains (training_results/l7, training_results/own)
    7: 'l7__r12_ft_e3.pt',
    8: 'own__r11_ft_e3.pt',
    9: 'own__r10_ft_e3.pt',
    10: 'l7__r8_ft_e3.pt',
    11: 'mnv3_all.pt',  # early ImageNet-pretrained model on all data (Dec 2026)
    # same checkpoints as 4 and 7, flown with --side-to-diag 0.4: pure sideways only when it scores >= 5x its own
    # diagonal, otherwise the dodge is flown as the diagonal (0.2 side penalty still hit poles sideways, Dec 14 20:27)
    12: 'r11__ftr8_exp2thr_both_e4_alldata_s21.pt',
    13: 'l7__r12_ft_e3.pt',
    # same again with --side-to-diag 0.8. Note: any value >= 0.5 means pure sideways never beats its own diagonal
    # (it keeps (1-F)*p, the diagonal gets F*p + its own), so in flight 0.8 picks the same moves as 1
    14: 'r11__ftr8_exp2thr_both_e4_alldata_s21.pt',
    15: 'l7__r12_ft_e3.pt',
    # threshold sweep between 0.4 (fails the X pattern) and 0.5+ (fails the 5-wide wall): pure sideways only when it
    # scores >= 1 / (1 - 2F) times its own diagonal (0.45 -> 10x, 0.47 -> ~17x)
    16: 'r11__ftr8_exp2thr_both_e4_alldata_s21.pt',
    17: 'r11__ftr8_exp2thr_both_e4_alldata_s21.pt',
    18: 'l7__r12_ft_e3.pt',
    19: 'l7__r12_ft_e3.pt',
    # Dec 14 night: + demos 73-92 (walls 73-78, X 79-85, recovery / landing pole 89-92) x4, training_results/xw.
    # Fly with NO side option: offline they already avoid the blind sideways move in the X and still slide at walls.
    20: 'xw__r12_ft_e3.pt',
    21: 'xw__r11_ft_e3.pt',
    22: 'xw__r10_ft_e3.pt',
    # Dec 14 late: walls quick retrain on own demos 73-92 (training_results/walls/SUMMARY.md), CPU, not flown; backup to Raj's xw (20-22)
    23: 'walls__r12_ft_e2.pt',
    24: 'walls__r10_ft_e2.pt',
    25: 'walls__r12_ft_e2.pt',
    # Dec 15 early: l7__r12 (#18) + demos 73-92 x2 (gentler than xw's x4), 3 epochs; training_results/n15/SUMMARY.md.
    # Same wall wrong-way fix as xw offline, keeps more of #18's robustness. Fly WITH side-to-diag 0.45, as #18.
    26: 'n15__x2_soup4.pt',
    27: 'n15__x2_e3_s2.pt',
}
# per-number extra fly_policy options
EXTRA = {12: ['--side-to-diag', '0.4'], 13: ['--side-to-diag', '0.4'],
         14: ['--side-to-diag', '0.8'], 15: ['--side-to-diag', '0.8'],
         16: ['--side-to-diag', '0.45'], 17: ['--side-to-diag', '0.47'],
         18: ['--side-to-diag', '0.45'], 19: ['--side-to-diag', '0.47'],
         23: ['--side-to-diag', '0.45'], 24: ['--side-to-diag', '0.45'],
         26: ['--side-to-diag', '0.45'], 27: ['--side-to-diag', '0.45']}  # 25 = 23 without the option
LABELS = {1: 'r14 soup', 2: 'r12', 3: 'r10', 4: 'r11', 5: 'r3', 6: 'r8',
          7: 'r12+l7', 8: 'r11+l7+own', 9: 'r10+l7+own', 10: 'r8+l7', 11: 'mnv3_all',
          12: 'r11 diag0.4', 13: 'r12+l7 diag0.4',
          14: 'r11 diag0.8', 15: 'r12+l7 diag0.8',
          16: 'r11 diag0.45', 17: 'r11 diag0.47', 18: 'r12+l7 diag0.45', 19: 'r12+l7 diag0.47',
          20: 'r12+xw', 21: 'r11+xw', 22: 'r10+xw',
          23: 'r12+walls diag0.45', 24: 'r10+walls diag0.45', 25: 'r12+walls',
          26: 'r12+l7+x2 soup diag0.45', 27: 'r12+l7+x2 s2 diag0.45'}
FIELDS = ['time', 'layout', 'num', 'model', 'battery_V', 'stop', 'policy_s', 'end_x', 'end_y', 'lr_flips', 'code', 'result']
CODES = {'ok': 3, 'miss': 2, 'hit': 1, 'fail': 0, 'x': None}   # x = discarded flight (battery, stray key, setup)


def score_table(log):
    """Model x layout table of the coded flights in the log: mean points (ok 3, miss 2, hit 1, fail 0)."""
    if not log.exists():
        print('  no flights logged yet\n')
        return
    rows = [r for r in csv.DictReader(open(log)) if r.get('code') in CODES and CODES[r['code']] is not None]
    if not rows:
        print('  no coded flights yet\n')
        return
    layouts = sorted({r['layout'] for r in rows})
    nums = sorted({int(r['num']) for r in rows})
    print(f"  {'#':>3} {'model':20s} " + ' '.join(f'{l:>7s}' for l in layouts) + '   mean  flights')
    out = []
    for n in nums:
        cells, allpts = [], []
        for l in layouts:
            pts = [CODES[r['code']] for r in rows if int(r['num']) == n and r['layout'] == l]
            allpts += pts
            cells.append(' '.join(str(p) for p in pts) if pts else '-')
        out.append((sum(allpts) / len(allpts), n, cells, len(allpts)))
    for mean, n, cells, k in sorted(out, reverse=True):
        print(f'  {n:>3} {LABELS[n]:20s} ' + ' '.join(f'{c:>7s}' for c in cells) + f'   {mean:4.2f}  {k}')
    print('  (points per flight: ok 3, miss 2, hit 1, fail 0)\n')


def fly(num, args):
    cmd = [sys.executable, '-u', str(ROOT / 'ai_outputs' / 'fly_policy.py'), '--ckpt', str(ROOT / 'models' / MODELS[num]),
           '--group', str(args.group), '--camera', str(args.camera), '--smooth', '0.7',
           '--land-distance', str(args.land_distance), '--max-time', str(args.max_time)]
    if args.stall_land:
        cmd += ['--stall-land', str(args.stall_land)]
    if args.hysteresis:
        cmd += ['--hysteresis', str(args.hysteresis)]
    if args.side_penalty:
        cmd += ['--side-penalty', str(args.side_penalty)]
    cmd += EXTRA.get(num, [])
    p = subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, bufsize=1)
    lines, bat, t0 = [], None, time.time()
    for line in p.stdout:
        lines.append(line)
        if not any(k in line for k in ('Warning', 'torch.load', 'AVCapture', 'LogEntry')):
            print(f'[{time.time() - t0:5.1f}] {line}', end='')
        m = re.search(r'Battery: ([\d.]+) V', line)
        if m:
            bat = float(m.group(1))
            if bat < args.min_volts:
                print(f'*** battery {bat} V < {args.min_volts} V: not taking off. Swap the battery. ***')
                p.stdin.close()
            else:
                p.stdin.write('\n')
                p.stdin.flush()
    p.wait()
    txt = ''.join(lines)
    ts = re.findall(r'^t=\s*[\d.]+s\s+x=\s*([-\d.]+)m y=\s*([-\d.]+)m\s+cmd vx=[-+\d.]+ vy=([-+\d.]+)', txt, re.M)
    vys = [float(t[2]) for t in ts]
    stop = re.search(r'(Stopped: [^\n]*?)(?=\. \d+ steps)', txt)
    pol = re.search(r'Policy in control', txt)
    steps = re.search(r'(\d+) steps', txt)
    return dict(time=time.strftime('%H:%M'), num=num, model=' '.join([MODELS[num]] + EXTRA.get(num, []) + (['side', str(args.side_penalty)] if args.side_penalty else [])), battery_V=bat or '',
                stop=stop.group(1) if stop else '', policy_s=f'{int(steps.group(1)) / 20:.0f}' if steps else '',
                end_x=ts[-1][0] if ts else '', end_y=ts[-1][1] if ts else '',
                lr_flips=sum(1 for a, b in zip(vys, vys[1:]) if a * b < 0), result=''), bool(pol)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--group', type=int, default=3)
    ap.add_argument('--camera', type=int, default=0)
    ap.add_argument('--land-distance', type=float, default=3.15)
    ap.add_argument('--max-time', type=float, default=50)
    ap.add_argument('--stall-land', type=float, default=2.8, help='0 = off')
    ap.add_argument('--hysteresis', type=float, default=0.1, help='0 = off')
    ap.add_argument('--side-penalty', type=float, default=0.0, help='prefer diagonals over pure sideways (0 = off; try 0.2)')
    ap.add_argument('--min-volts', type=float, default=3.7)
    ap.add_argument('--log', default=str(ROOT / 'flight_logs' / f'eval_{time.strftime("%Y-%m-%d")}.csv'))
    args = ap.parse_args()

    log = Path(args.log)
    print('Models:  ' + '   '.join(f'{k} = {LABELS[k]}' for k in MODELS))
    print(f'Options: land {args.land_distance} m, max {args.max_time:.0f} s, stall-land {args.stall_land or "off"}, '
          f'hysteresis {args.hysteresis or "off"}. Log: {log}\n')
    if log.exists() and next(csv.reader(open(log)), []) != FIELDS:
        log = log.with_name(log.stem + '_layouts.csv')   # older log without the layout column: start a new file
        print(f'Older log format; writing to {log}\n')
    print('Results: ok (in box, no hits) | miss (no hits, outside box) | hit (touched a pole, finished) | '
          'fail (stuck / crashed / short) | x (discard), then an optional note.')
    print("At the model prompt: n = new layout, s = score table, q = quit.\n")
    layout = ''
    while not layout:
        layout = input('Layout name (e.g. A, B-x, C-wall): ').strip()
    last = None
    while True:
        s = input(f'[layout {layout}] Model number (Enter = {last}, n / s / q): ').strip().lower() if last else \
            input(f'[layout {layout}] Model number (n / s / q): ').strip().lower()
        if s == 'q':
            score_table(log)
            break
        if s == 's':
            score_table(log)
            continue
        if s == 'n':
            new_layout = input('New layout name: ').strip()
            layout = new_layout or layout
            continue
        if s == '' and last:
            num = last
        elif s.isdigit() and int(s) in MODELS:
            num = int(s)
        else:
            print(f'  1-{max(MODELS)} or q')
            continue
        last = num
        print(f'--- #{num} {MODELS[num]} ' + ' '.join(EXTRA.get(num, [])) + ' ---')
        row, flew = fly(num, args)
        print(f'=== #{num}: {row["stop"] or "no flight"} | {row["policy_s"]} s | end y {row["end_y"]} m (+ = left) | '
              f'flips {row["lr_flips"]} | battery {row["battery_V"]} V')
        if not flew:
            print('    (not logged: the policy never started)\n')
            continue
        while True:
            res = input(f'Result for #{num} on {layout} (ok / miss / hit / fail / x + note): ').strip()
            code = res.split()[0].lower() if res else ''
            if code in CODES:
                break
            print('  start with ok, miss, hit, fail or x')
        row.update(layout=layout, code=code, result=res[len(code):].strip())
        new = not log.exists()
        with open(log, 'a', newline='') as f:
            w = csv.DictWriter(f, FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)
        print()


if __name__ == '__main__':
    main()
