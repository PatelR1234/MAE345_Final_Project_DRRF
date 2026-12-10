"""What the policy saw and chose on the final straight (after the poles) of each recorded flight.

    python ai_outputs/final_straight.py                 # all valid runs, x >= 1.6 m
    python ai_outputs/final_straight.py --from-x 1.4 --ckpt models/mnv3_all.pt

Needs the flight frames in flight_logs/run_*/images/ (not in git; they come from the flight-data zip).
Re-runs the classify model on every frame (raw probabilities, no smoothing) and writes, in
eval_videos/final_straight/:
  <run>.jpg      contact sheet: frames along the final straight with position, yaw, the command flown
                 and the model's probabilities (L = left, FL = forward-left, F, FR, R)
  paths.png      y (left +) against x for every run, coloured by result
  summary.csv    per run: drift, yaw change, share of steering commands, mean P(steer left / right)
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))
from dataloader import preprocess_frame  # noqa: E402
from fly_policy import PolicyRunner  # noqa: E402

SKIP = ('INVALID', 'no takeoff')


def name(a):
    vx, vy = a[0], a[1]
    side = 'L' if vy > 0.05 else 'R' if vy < -0.05 else ''
    return ('F' + side) if vx > 0.05 else (side or 'H')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--logs', default=str(ROOT / 'flight_logs'))
    p.add_argument('--ckpt', default=str(ROOT / 'models' / 'mnv3_all.pt'))
    p.add_argument('--from-x', type=float, default=1.6, help='final straight starts here (m forward)')
    p.add_argument('--tiles', type=int, default=8)
    p.add_argument('--out', default=str(ROOT / 'eval_videos' / 'final_straight'))
    args = p.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    notes = json.load(open(Path(args.logs) / 'notes.json'))
    pol = PolicyRunner(args.ckpt)
    assert pol.config['mode'] == 'classify', 'needs a classify checkpoint (probabilities)'
    names = [name(a.tolist()) for a in pol.action_set]
    allowed = pol.allowed.numpy()
    left = np.array([n in ('L', 'FL') for n in names]) & allowed
    right = np.array([n in ('R', 'FR') for n in names]) & allowed

    rows, paths = [], []
    for run in sorted(Path(args.logs).glob('run_*')):
        result = notes.get(run.name, {}).get('result', '?')
        if any(s in result for s in SKIP) or not (run / 'images').exists():
            continue
        log = json.load(open(run / 'data_log.json'))
        meta = json.load(open(run / 'metadata.json'))
        crop = meta['crop_top']
        x0, y0 = log[0]['state']['x'], log[0]['state']['y']
        xs = np.array([s['state']['x'] - x0 for s in log])
        ys = np.array([s['state']['y'] - y0 for s in log])
        yaw = np.array([s['state']['yaw'] for s in log])
        paths.append((run.name, result, xs, ys))
        idx = [i for i in range(len(log)) if xs[i] >= args.from_x]
        if not idx:
            continue

        probs = []
        for i in idx:
            img = cv2.imread(str(run / log[i]['image_path']))
            raw = np.zeros((crop + img.shape[0], img.shape[1], 3), np.uint8)  # frames were saved cropped
            raw[crop:] = img
            with torch.no_grad():
                x = preprocess_frame(raw, pol.crop_top, pol.image_size)
                probs.append(pol.model(x, None).float()[0].softmax(0).numpy())
        probs = np.array(probs)
        flown = [log[i]['action'] for i in idx]
        steer = np.mean([abs(a[1]) > 0.05 for a in flown])
        rows.append({
            'run': run.name, 'result': result, 'steps': len(idx),
            'y_change_m': round(float(ys[idx[-1]] - ys[idx[0]]), 2),
            'y_end_m': round(float(ys[idx[-1]]), 2),
            'yaw_change_deg': round(float(yaw[idx[-1]] - yaw[idx[0]]), 1),
            'steer_frac': round(float(steer), 2),
            'p_left': round(float(probs[:, left].sum(1).mean()), 2),
            'p_right': round(float(probs[:, right].sum(1).mean()), 2),
            'p_fwd': round(float(probs[:, [n == 'F' for n in names]].sum(1).mean()), 2),
        })

        # contact sheet
        pick = np.linspace(0, len(idx) - 1, min(args.tiles, len(idx))).astype(int)
        tiles = []
        for k in pick:
            i = idx[k]
            img = cv2.resize(cv2.imread(str(run / log[i]['image_path'])), (400, 231))
            pr = probs[k]
            txt = [f"t{i} x={xs[i]:.2f} y={ys[i]:+.2f} yaw={yaw[i]:+.0f}",
                   f"flew {name(log[i]['action'])}  " +
                   ' '.join(f"{n}{pr[j]:.2f}" for j, n in enumerate(names) if allowed[j])]
            bar = np.full((44, 400, 3), 30, np.uint8)
            for r, t in enumerate(txt):
                cv2.putText(bar, t, (5, 17 + 20 * r), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
            tiles.append(np.vstack([img, bar]))
        while len(tiles) % 4:
            tiles.append(np.zeros_like(tiles[0]))
        sheet = np.vstack([np.hstack(tiles[r:r + 4]) for r in range(0, len(tiles), 4)])
        head = np.full((36, sheet.shape[1], 3), 0, np.uint8)
        cv2.putText(head, f"{run.name}  {result}  (y + = left)", (8, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (0, 255, 255), 2)
        cv2.imwrite(str(out / f"{run.name}.jpg"), np.vstack([head, sheet]))
        print(f"{run.name}: {rows[-1]}")

    with open(out / 'summary.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 6))
    for n, res, xs, ys in paths:
        c = 'tab:green' if 'GOAL' in res else 'tab:red' if 'miss' in res else 'tab:gray'
        ax.plot(ys, xs, color=c, alpha=0.8)
        ax.annotate(n[-6:], (ys[-1], xs[-1]), fontsize=7, color=c)
    ax.axhline(args.from_x, ls='--', color='k', lw=0.8)
    ax.invert_xaxis()
    ax.set_xlabel('y (m, left +; plotted left = left)')
    ax.set_ylabel('x forward (m)')
    ax.set_title('Flight paths from the takeoff point (green goal, red miss)')
    fig.tight_layout()
    fig.savefig(out / 'paths.png', dpi=120)
    print(f"\nWrote {out}")


if __name__ == '__main__':
    main()
