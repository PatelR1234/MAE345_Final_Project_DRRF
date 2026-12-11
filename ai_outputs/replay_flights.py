"""Replay the recorded flights (flight_logs/run_*, frames from the flight-data zip) through checkpoints:
open loop, flight mask, --smooth 0.7. For each miss with a known side (notes.json: "left"/"right" in the result),
on the final straight (x >= 1.6 m): % of frames where the model steers toward the box / away from it.

    python ai_outputs/replay_flights.py models/mnv3_all.pt models/m3mac__*.pt

Open loop: the frames are what the OLD model flew, so this shows whether a model would have started steering
onto the box, not where it would have landed.
"""
import sys, json, glob
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'ai_outputs'))
import cv2, numpy as np
from fly_policy import PolicyRunner
notes = json.load(open(ROOT / 'flight_logs' / 'notes.json'))
runs = []
for run in sorted((ROOT / 'flight_logs').glob('run_*')):
    res = notes.get(run.name, {}).get('result', '')
    if not (run / 'images').exists() or 'INVALID' in res or 'no takeoff' in res: continue
    want = -1 if 'left' in res else (1 if 'right' in res else 0)   # vy sign toward the box (left = +vy)
    goal = 'GOAL' in res
    if want == 0 and not goal: continue
    log = json.load(open(run / 'data_log.json')); crop = json.load(open(run / 'metadata.json'))['crop_top']
    frames = []
    for e in log:
        img = cv2.imread(str(run / e['image_path']))
        if img is None: frames.append(None); continue
        raw = np.zeros((crop + img.shape[0], img.shape[1], 3), np.uint8); raw[crop:] = img
        frames.append(raw)
    x0 = log[0]['state']['x']
    runs.append((run.name, res, want, goal, log, frames, x0))
print("runs:", [(r[0][-6:], r[1]) for r in runs])
for ck in sys.argv[1:]:
    pol = PolicyRunner(ck, smooth=0.7, allow=())
    tow = away = n = 0; gsteer = gn = 0; per = []
    for name, res, want, goal, log, frames, x0 in runs:
        pol.ema = None; t = a = m = 0
        for e, raw in zip(log, frames):
            if raw is None: continue
            pred, _ = pol(raw, e['state'])
            if e['state']['x'] - x0 < 1.6: continue
            vy = pred[1]; m += 1
            if want:
                t += vy * want > 0.05; a += vy * want < -0.05
            else:
                gsteer += abs(vy) > 0.05; gn += 1
        if want:
            tow += t; away += a; n += m; per.append(f"{100*t/max(m,1):.0f}/{100*a/max(m,1):.0f}")
    print(f"{Path(ck).name:42s} misses: toward box {100*tow/n:5.1f}%  away {100*away/n:5.1f}%   per run (toward/away) {' '.join(per)}   goal runs steer {100*gsteer/max(gn,1):.0f}%", flush=True)
