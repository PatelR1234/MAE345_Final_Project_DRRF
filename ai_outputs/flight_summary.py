"""Summarize every policy flight in flight_logs/ into one table, with your notes.

    python ai_outputs/flight_summary.py                       # rebuild flight_logs/FLIGHTS.md + flights.csv
    python ai_outputs/flight_summary.py --last --result miss --miss "0.6 m left of goal" \
        --note "cleared blue pole, drifted left the whole way"   # annotate the newest run
    python ai_outputs/flight_summary.py --run run_20261210_162743 --result ...   # annotate a given run

Notes (what you saw: result, how far off, pole hits) live in flight_logs/notes.json, the
only place for things the log can't measure. Metrics come from each run's data_log.json /
metadata.json (fly_policy.py --record). FLIGHTS.md, flights.csv and notes.json are tracked
in git; the run folders (images) are not.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import csv
import json

import cv2
import numpy as np

LOGS = ROOT / 'flight_logs'
NOTES = LOGS / 'notes.json'
JUMP_M = 0.10   # planar position change in one log step (50 ms) above this = bump / estimator jump
STEER = 0.05    # |vy| command above this counts as steering

COLUMNS = ['run', 'ckpt', 'mode', 'smooth', 'land_distance', 'options', 'result', 'miss', 'took_off', 'policy_s', 'steps',
           'x_travelled', 'y_start', 'y_end', 'y_drift', 'mean_vx', 'mean_abs_vy', 'max_abs_vy',
           'steer_frac', 'action_switches', 'z_std', 'vbat_start', 'vbat_end', 'static_frames',
           'pos_jumps', 'stop_reason', 'note']


def load_notes():
    return json.loads(NOTES.read_text()) if NOTES.exists() else {}


def is_static(path):
    from fly_policy import frame_is_static
    img = cv2.imread(str(path))
    return img is None or frame_is_static(img)


def options(flight):
    """fly_policy.py options that change the flying, when on (logged since Dec 13: commit, hysteresis, stall_land)."""
    out = []
    if flight.get('commit'):
        out.append(f"commit {flight['commit']}")
    if flight.get('hysteresis'):
        out.append(f"hyst {flight['hysteresis']}")
    if flight.get('stall_land'):
        out.append(f"stall {flight['stall_land']}/{flight.get('stall_dx', 0.05)}m/{flight.get('stall_time', 3.0)}s")
    return ', '.join(out)


def summarize(run_dir, notes):
    log = json.loads((run_dir / 'data_log.json').read_text())
    meta = json.loads((run_dir / 'metadata.json').read_text())
    flight = meta.get('flight', {})
    note = notes.get(run_dir.name, {})
    get = lambda k, default='': flight.get(k, note.get(k, default))  # log first, then notes backfill

    st = [e['state'] for e in log]
    act = np.array([e['action'] for e in log], dtype=float)
    x = np.array([s.get('x', 0.0) for s in st])
    y = np.array([s.get('y', 0.0) for s in st])
    z = np.array([s.get('z', 0.0) for s in st])
    vb = np.array([s['vbat'] for s in st if 'vbat' in s])
    step = np.hypot(np.diff(x), np.diff(y)) if len(x) > 1 else np.zeros(0)
    ts = [e['timestamp'] for e in log]
    return {
        'run': run_dir.name,
        'ckpt': Path(str(get('ckpt', '?'))).name,
        'mode': get('mode', '?'),
        'smooth': get('smooth', '?'),
        'land_distance': get('land_distance', '?'),
        'options': options(flight),
        'result': note.get('result', ''),
        'miss': note.get('miss', ''),
        'took_off': bool(z.max() > 0.3) if len(z) else False,
        'policy_s': round(ts[-1] - ts[0], 1) if ts else 0,
        'steps': len(log),
        'x_travelled': round(float(x[-1] - x[0]), 2),
        'y_start': round(float(y[0]), 2),
        'y_end': round(float(y[-1]), 2),
        'y_drift': round(float(y[-1] - y[0]), 2),   # + = left (Crazyflie frame)
        'mean_vx': round(float(act[:, 0].mean()), 3),
        'mean_abs_vy': round(float(np.abs(act[:, 1]).mean()), 3),
        'max_abs_vy': round(float(np.abs(act[:, 1]).max()), 3),
        'steer_frac': round(float((np.abs(act[:, 1]) > STEER).mean()), 2),
        'action_switches': int((np.abs(np.diff(act[:, :2], axis=0)).sum(1) > 0.1).sum()),
        'z_std': round(float(z.std()), 3),   # height wobble (steady flights ~0.015 m)
        'vbat_start': round(float(vb[0]), 2) if len(vb) else '',
        'vbat_end': round(float(vb[-1]), 2) if len(vb) else '',
        'static_frames': sum(is_static(run_dir / e['image_path']) for e in log),
        'pos_jumps': int((step > JUMP_M).sum()),
        'stop_reason': flight.get('stop_reason') or note.get('stop_reason', ''),
        'note': note.get('note', ''),
    }


def write_tables(rows):
    with open(LOGS / 'flights.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    show = ['run', 'ckpt', 'smooth', 'land_distance', 'options', 'result', 'miss', 'x_travelled', 'y_drift',
            'steer_frac', 'action_switches', 'z_std', 'vbat_start', 'static_frames', 'pos_jumps',
            'stop_reason', 'note']
    lines = ['# Policy flights', '',
             'Built by `python ai_outputs/flight_summary.py` from `flight_logs/run_*` + `notes.json`. '
             'Don\'t edit by hand: add notes with `--last` / `--run`.', '',
             f'y_drift: + = left. steer_frac: share of steps with |vy| > {STEER} m/s. '
             f'pos_jumps: position steps > {JUMP_M} m in 50 ms (bumps or estimator jumps). '
             'action_switches: steps where the vx/vy command changed by > 0.1. z_std: height wobble (m). '
             'vbat: battery V (logged from run 5 on). options: fly_policy.py --commit / --hysteresis / --stall-land when on. '
             'All columns in `flights.csv`.', '',
             '| ' + ' | '.join(show) + ' |', '|' + '---|' * len(show)]
    for r in rows:
        lines.append('| ' + ' | '.join(str(r[k]).replace('|', '/') for k in show) + ' |')
    (LOGS / 'FLIGHTS.md').write_text('\n'.join(lines) + '\n')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--run', help='run folder name to annotate')
    p.add_argument('--last', action='store_true', help='annotate the newest run')
    p.add_argument('--result', help='e.g. goal / miss / pole hit / net / no takeoff')
    p.add_argument('--miss', help='how far off the goal, e.g. "0.6 m left"')
    p.add_argument('--note', help='free text: what you saw')
    args = p.parse_args()

    runs = sorted(d for d in LOGS.glob('run_*') if (d / 'data_log.json').exists())
    notes = load_notes()
    target = runs[-1].name if args.last and runs else args.run
    if target:
        entry = notes.setdefault(target, {})
        for k in ('result', 'miss', 'note'):
            if getattr(args, k) is not None:
                entry[k] = getattr(args, k)
        NOTES.write_text(json.dumps(notes, indent=2) + '\n')
        print(f'Noted {target}: {entry}')

    rows = [summarize(d, notes) for d in runs]
    write_tables(rows)
    print((LOGS / 'FLIGHTS.md').read_text())


if __name__ == '__main__':
    main()
