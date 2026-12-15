"""
Disarmed hand-held hardware-in-the-loop test of a policy checkpoint. NO drone connection: nothing is armed.

    python ai_outputs/frozen/hil_dry_run.py --ckpt checkpoints/frozen__dinov2_b21t3_s0.pt --camera 0

Reads live 640x480 frames from the receiver (--camera), runs dataloader.preprocess_frame(frame, crop, size) with
the checkpoint's own crop / image size (exactly the training input), and shows at 20 Hz:
the commanded [vx, vy, vz, yaw_rate] (flight mask + EMA --smooth, as fly_policy.py), the top-3 classes,
an arrow for the move, and model latency (warns when over the 50 ms budget). The crop line is drawn on the frame.
Walk the receiver + drone camera through the course by hand and check it steers away from poles.
Keys in the window: q / esc = quit, s = toggle smoothing.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent if (HERE.parent.parent / 'dataloader.py').exists() else HERE
sys.path[:0] = [str(ROOT), str(HERE)]

import argparse
import time

import cv2
import numpy as np
import torch

from dataloader import preprocess_frame
from frozen_model import load_checkpoint, flight_mask, action_name, pick_device


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--ckpt', required=True)
    p.add_argument('--camera', type=int, default=0)
    p.add_argument('--rate', type=float, default=20.0)
    p.add_argument('--smooth', type=float, default=0.7)
    p.add_argument('--device', default='auto', help='auto = cuda, else mps, else cpu')
    args = p.parse_args()

    device = pick_device(args.device)
    model, ck = load_checkpoint(args.ckpt, device)
    crop, size = ck['stats']['crop_top'], tuple(ck['stats']['image_size'])
    aset = torch.tensor(ck['stats']['action_set'], dtype=torch.float32)
    mask = flight_mask(ck['stats']['action_set']).float()
    names = [action_name(a) for a in ck['stats']['action_set']]
    print(f'{args.ckpt}: {ck["config"].get("arch")} on {device}, crop {crop}, image {size}, {len(names)} classes')

    cap = cv2.VideoCapture(args.camera)
    ok, frame = cap.read()
    if not ok or frame.shape[:2] != (480, 640):
        raise SystemExit(f'camera {args.camera}: expected the receiver\'s 640x480 frames, got '
                         f'{None if not ok else frame.shape}. Check the index (camera_test.ipynb).')
    with torch.no_grad():                                  # warm-up (first MPS / CUDA call is slow)
        model(preprocess_frame(frame, crop, size).to(device))

    ema, smooth_on, period = None, True, 1.0 / args.rate
    lat_hist = []
    while True:
        t0 = time.perf_counter()
        ok, frame = cap.read()
        if not ok:
            print('no frame')
            time.sleep(0.05)
            continue
        t1 = time.perf_counter()
        with torch.no_grad():
            probs = model(preprocess_frame(frame, crop, size).to(device)).float().softmax(1)[0].cpu()
        lat = 1000 * (time.perf_counter() - t1)
        lat_hist = (lat_hist + [lat])[-40:]
        s = args.smooth if smooth_on else 0.0
        ema = probs if ema is None else s * ema + (1 - s) * probs
        k = int((ema * mask).argmax())
        vx, vy, vz, yaw = aset[k].tolist()

        view = frame.copy()
        cv2.line(view, (0, crop), (639, crop), (0, 255, 255), 1)
        cx, cy = 320, 300
        cv2.arrowedLine(view, (cx, cy), (int(cx - vy * 600), int(cy - vx * 600)), (0, 0, 255), 4, tipLength=0.3)
        top = torch.argsort(probs, descending=True)[:3].tolist()
        med = float(np.median(lat_hist))
        lines = [f'cmd {names[k]}  vx {vx:+.2f} vy {vy:+.2f} vz {vz:+.2f} yaw {yaw:+.0f}',
                 'top3 ' + '  '.join(f'{names[j]} {probs[j]:.2f}' for j in top),
                 f'latency {lat:.0f} ms (median {med:.0f}){"  OVER 50 ms" if med > 50 else ""}  '
                 f'EMA {"on " + str(args.smooth) if smooth_on else "off"}  DISARMED dry run']
        for i, t in enumerate(lines):
            cv2.putText(view, t, (8, 22 + 22 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3)
            cv2.putText(view, t, (8, 22 + 22 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                        (0, 0, 255) if (i == 2 and med > 50) else (255, 255, 255), 1)
        cv2.imshow('HIL dry run (q = quit)', view)
        print(f'\r{lines[0]} | {lat:.0f} ms   ', end='', flush=True)
        key = cv2.waitKey(1) & 0xFF
        if key in (ord('q'), 27):
            break
        if key == ord('s'):
            smooth_on = not smooth_on
        time.sleep(max(0.0, period - (time.perf_counter() - t0)))
    cap.release()
    cv2.destroyAllWindows()
    print()


if __name__ == '__main__':
    main()
