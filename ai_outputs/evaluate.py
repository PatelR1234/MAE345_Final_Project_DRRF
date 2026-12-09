"""
Replay demos through a trained policy, offline (no drone).

    python ai_outputs/evaluate.py --ckpt checkpoints/policy.pt                 # the checkpoint's validation trials
    python ai_outputs/evaluate.py --ckpt checkpoints/policy.pt --trials 3 17   # specific trials
    python ai_outputs/evaluate.py ... --video                                  # + eval_videos/trial_XX.mp4

For each trial: how often the policy picks the pilot's action, and how often it
at least steers the same way (left / straight / right). With --video, every
frame is drawn with the pilot's command (green) and the policy's (red): good
for spotting where it goes wrong, and for the demo-day slides.

The frames go through the same raw-frame path as flight (preprocess_frame), so
this also checks the flight-time preprocessing.
"""

import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent  # repo root: dataloader.py, il_dataset/, checkpoints/
sys.path.insert(0, str(ROOT))

import argparse

import cv2
import numpy as np
import torch

from dataloader import split_trials, CrazyflieILDataset, STATE_KEYS
from fly_policy import PolicyRunner
from policy_model import nearest_action_class


def side(vy):
    return 0 if abs(vy) < 1e-6 else (1 if vy > 0 else -1)


def draw_arrow(img, action, color, label, row):
    """Top-down arrow: up = forward (vx), left = +vy (the drone's left)."""
    h, w = img.shape[:2]
    c = (w // 2, h - 40)
    vx, vy = action[0], action[1]
    end = (int(c[0] - vy / 0.2 * 35), int(c[1] - vx / 0.2 * 35))
    if (vx, vy) == (0, 0):
        cv2.circle(img, c, 6, color, 2)
    else:
        cv2.arrowedLine(img, c, end, color, 3, tipLength=0.3)
    cv2.putText(img, f"{label}: vx={vx:+.2f} vy={vy:+.2f} vz={action[2]:+.2f} yaw={action[3]:+.0f}",
                (10, 20 + 20 * row), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--ckpt', default=str(ROOT / 'checkpoints' / 'policy.pt'))
    p.add_argument('--data', default=str(ROOT / 'il_dataset'))
    p.add_argument('--trials', type=int, nargs='*', help='default: the validation trials of the checkpoint')
    p.add_argument('--smooth', type=float, default=0.0, help='same as fly_policy.py --smooth')
    p.add_argument('--allow', default='vertical,yaw,backward,hover',
                   help='action mask, as in fly_policy.py (default: no masking)')
    p.add_argument('--video', action='store_true')
    args = p.parse_args()

    allow = {a for a in args.allow.split(',') if a}
    policy = PolicyRunner(args.ckpt, smooth=args.smooth, allow=allow)
    trials = args.trials
    if not trials:
        a = torch.load(args.ckpt, map_location='cpu').get('args', {})
        _, trials = split_trials(args.data, a.get('val_fraction', 0.2), a.get('seed', 0))
        print(f"Validation trials of this checkpoint: {trials}")

    out_dir = ROOT / 'eval_videos'
    totals = np.zeros(3)
    for n in trials:
        ds = CrazyflieILDataset(args.data, trial_numbers=[n], stats=policy.stats, verbose=False)
        trial = ds.trials[0]
        crop = trial['metadata']['crop_top']
        policy.ema = None
        writer = None
        exact = same_side = count = 0
        for _, i in ds.samples:
            entry = trial['data_log'][i]
            saved = cv2.imread(str(trial['trial_dir'] / entry['image_path']))
            raw = np.vstack([np.zeros((crop, 640, 3), np.uint8), saved])  # back to a 480-row frame
            pred, _ = policy(raw, entry['state'])
            demo = entry['action']
            # Score against the demo action set. A regression output is continuous, so snap it
            # to the nearest demo action first (as train.py does); otherwise it is never "exact"
            # and any tiny vy counts as steering. The video still shows the raw command.
            scored = pred
            if policy.config['mode'] == 'regress':
                i = int(nearest_action_class(torch.tensor([pred], dtype=torch.float32), policy.action_set)[0])
                scored = policy.action_set[i].tolist()
            exact += int(np.allclose(scored, demo, atol=1e-3))
            same_side += int(side(scored[1]) == side(demo[1]))
            count += 1
            if args.video:
                if writer is None:
                    out_dir.mkdir(exist_ok=True)
                    path = out_dir / f"trial_{n:02d}.mp4"
                    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*'avc1'), 18,
                                             (saved.shape[1], saved.shape[0]))
                    if not writer.isOpened():  # no H.264 encoder: fall back
                        path = path.with_suffix('.avi')
                        writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*'MJPG'), 18,
                                                 (saved.shape[1], saved.shape[0]))
                img = saved.copy()
                draw_arrow(img, demo, (0, 200, 0), 'pilot ', 0)
                draw_arrow(img, pred, (0, 0, 255), 'policy', 1)
                writer.write(img)
        if writer is not None:
            writer.release()
        totals += [exact, same_side, count]
        print(f"trial_{n:02d}: {count:4d} frames, exact action {100 * exact / count:5.1f}%, "
              f"same steering side {100 * same_side / count:5.1f}%"
              + (f"  -> {path}" if args.video else ""))
    print(f"\nAll: exact action {100 * totals[0] / totals[2]:.1f}%, "
          f"same steering side {100 * totals[1] / totals[2]:.1f}%  ({int(totals[2])} frames)")


if __name__ == '__main__':
    main()
