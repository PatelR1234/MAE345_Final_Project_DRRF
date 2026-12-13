"""Per-trial report on a folder of demos in the course format (another team's data, our own, the staff's).

    python ai_outputs/inspect_demos.py other_team_data --csv other_team_data/inspect.csv
    python ai_outputs/inspect_demos.py other_team_data --compare imitation_data il_dataset

Per trial: steps, images missing, duration, rate / max gap, crop, start (x, y), end x (forward distance),
lateral range, z mean / std, action keys used (fwd, left, right, diagonals, back, yaw, up/down, idle),
mid-flight idle seconds (idle that the dataloader's leading/trailing trim does not remove), recording date.
--compare: flags trials whose first frames are byte-identical to a trial in another folder (duplicates).
Read-only: never changes the data.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np


def key_name(a):
    vx, vy, vz, yaw = a
    p = []
    if vx > 0: p.append('fwd')
    if vx < 0: p.append('back')
    if vy > 0: p.append('left')
    if vy < 0: p.append('right')
    if vz: p.append('up' if vz > 0 else 'down')
    if yaw: p.append('yaw')
    return '+'.join(p) or 'idle'


def frame_hashes(d, log, n=3):
    out = []
    for e in log[5:5 + n]:
        f = d / e['image_path']
        if f.exists():
            out.append(hashlib.md5(f.read_bytes()).hexdigest())
    return tuple(out)


def inspect(d):
    r = dict(trial=d.name)
    if not (d / 'data_log.json').exists():
        r['problem'] = 'no data_log.json'
        return r, None
    log = json.load(open(d / 'data_log.json'))
    meta = json.load(open(d / 'metadata.json')) if (d / 'metadata.json').exists() else {}
    if not log:
        r['problem'] = 'empty log'
        return r, None
    t = np.array([e['timestamp'] for e in log])
    st = {k: np.array([e['state'][k] for e in log]) for k in ('x', 'y', 'z')}
    acts = [tuple(e['action']) for e in log]
    keys = [key_name(a) for a in acts]
    moving = [i for i, k in enumerate(keys) if k != 'idle']
    first, last = (moving[0], moving[-1]) if moving else (0, -1)
    mid_idle = sum(1 for k in keys[first:last + 1] if k == 'idle')
    dts = np.diff(t) if len(t) > 1 else np.array([0.0])
    missing = sum(1 for e in log if not (d / e['image_path']).exists())
    kc = Counter(keys)
    when = ''
    img0 = d / log[0]['image_path']
    if img0.exists():
        when = dt.datetime.fromtimestamp(img0.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
    r.update(steps=len(log), missing_images=missing, duration=round(float(t[-1] - t[0]), 1),
             rate_hz=round(len(log) / max(1e-6, t[-1] - t[0]), 1), max_gap_ms=int(dts.max() * 1000),
             crop=meta.get('crop_top'), camera=meta.get('camera_index'),
             start_x=round(float(st['x'][0]), 2), start_y=round(float(st['y'][0]), 2),
             end_x=round(float(st['x'][-1]), 2), end_y=round(float(st['y'][-1]), 2),
             forward=round(float(st['x'][-1] - st['x'][0]), 2),
             y_min=round(float(st['y'].min()), 2), y_max=round(float(st['y'].max()), 2),
             z_mean=round(float(st['z'].mean()), 2), z_std=round(float(st['z'][first:last + 1].std()), 3),
             mid_idle_s=round(mid_idle * float(np.median(dts)), 1),
             back=kc.get('back', 0) + sum(v for k, v in kc.items() if k.startswith('back+')),
             yaw=sum(v for k, v in kc.items() if 'yaw' in k),
             vertical=sum(v for k, v in kc.items() if 'up' in k or 'down' in k),
             keys=' '.join(f'{k}:{v}' for k, v in kc.most_common()),
             speeds=' '.join(sorted({f'{abs(v):.2f}' for a in acts for v in a[:2] if v})),
             recorded=when, problem='' if missing == 0 else f'{missing} images missing')
    return r, frame_hashes(d, log)


def trials(folder):
    return sorted((p for p in Path(folder).iterdir() if p.is_dir() and p.name.startswith('trial_')),
                  key=lambda p: int(p.name.split('_')[1]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folder')
    ap.add_argument('--csv')
    ap.add_argument('--compare', nargs='*', default=[])
    a = ap.parse_args()
    rows, hashes = [], {}
    for d in trials(a.folder):
        r, h = inspect(d)
        rows.append(r)
        hashes[d.name] = h
    known = {}
    for f in a.compare:
        for d in trials(f):
            if (d / 'data_log.json').exists():
                h = frame_hashes(d, json.load(open(d / 'data_log.json')))
                if h:
                    known[h] = f'{Path(f).name}/{d.name}'
    for r in rows:
        r['duplicate_of'] = known.get(hashes.get(r['trial']), '') if hashes.get(r['trial']) else ''
    cols = list(dict.fromkeys(k for r in rows for k in r))
    for r in rows:
        print('  '.join(f'{k}={r.get(k, "")}' for k in cols if k not in ('keys',)) + f"\n      keys: {r.get('keys', '')}")
    if a.csv:
        with open(a.csv, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        print('wrote', a.csv)


if __name__ == '__main__':
    main()
