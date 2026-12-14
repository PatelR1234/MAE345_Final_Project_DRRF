"""
Hand-held hardware-in-the-loop check: live receiver video -> policy -> annotated preview. Motors never armed,
no radio used (cflib isn't even imported).

    python ai_outputs/hil_dry_run.py --checkpoint models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt --camera 0 --duration 60
    python ai_outputs/hil_dry_run.py --checkpoint ... --source flight_logs/run_20261210_162227/images   # replay, no receiver

Power the drone (camera + VTX on), keep the props off or the drone disarmed, and walk it through the course
at hover height (~0.5 m) and roughly flight speed (~0.2 m/s). Watch that it steers AWAY from each pole and
onto the box on the final straight.

Uses fly_policy.py's own pieces, so what you see is what the flight loop would do:
  LatestFrameCamera  newest frame only, refuses a camera that isn't 640x480 (= not the receiver)
  PolicyRunner       preprocess_frame with the checkpoint's crop / image size, action mask, EMA --smooth
  frame_is_static    frames the flight loop would HOLD on (receiver static / blank) are shown as HOLD and
                     not fed to the policy, exactly as in flight
Preview: the grey band is the cropped-off top (the network never sees it); inset = the network's input;
arrow = command seen from above (up = forward, left = the drone's left); bars = smoothed probabilities.
Keys in the window: q or esc = stop. Ctrl-C also stops.

Saved to --out (default eval_videos/hil/<timestamp>/, git-ignored): preview.mp4 (annotated), steps.csv
(time, frame age, hold, command, confidence, inference ms, every smoothed probability) and summary.json
(rate achieved, latency mean / p95 / max, action mix, side switches per second, % hold). --frames also writes
a demo-format folder (images/, data_log.json, metadata.json; state all zeros: no drone) for evaluate-style replay.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import csv
import json
import time

import cv2
import numpy as np
import torch

from dataloader import preprocess_frame, IMAGENET_MEAN, IMAGENET_STD, STATE_KEYS
from fly_policy import LatestFrameCamera, PolicyRunner, FlightRecorder, frame_is_static


NO_STATE = {k: 0.0 for k in STATE_KEYS}   # no drone: --frames logs carry zeros so demo tools can read them


def action_name(a):
    vx, vy, vz, yaw = a
    parts = []
    if vx > 1e-6: parts.append('fwd')
    if vx < -1e-6: parts.append('back')
    if vy > 1e-6: parts.append('left')
    if vy < -1e-6: parts.append('right')
    if vz > 1e-6: parts.append('up')
    if vz < -1e-6: parts.append('down')
    if yaw > 1e-6: parts.append('yawL')
    if yaw < -1e-6: parts.append('yawR')
    return '-'.join(parts) or 'hover'


class FileSource:
    """Stand-in for LatestFrameCamera: plays a video file or a folder of saved frames in real time.
    Saved demo / flight frames are already cropped: the missing top rows are padded back as black."""

    def __init__(self, path):
        path = Path(path)
        self.t0, self.done = time.time(), False
        if path.is_dir():
            self.files = sorted(path.glob('*.jpg')) + sorted(path.glob('*.png'))
            if not self.files:
                raise SystemExit(f"no images in {path}")
            meta = path.parent / 'metadata.json'
            self.fps = json.load(open(meta)).get('collection_rate_hz', 20) if meta.exists() else 20
            self.cap = None
        else:
            self.cap = cv2.VideoCapture(str(path))
            if not self.cap.isOpened():
                raise SystemExit(f"can't open {path}")
            self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 20
            self.files, self.pos, self.frame = None, -1, None

    @staticmethod
    def _raw(img):
        if img.shape[1] != 640:
            img = cv2.resize(img, (640, round(img.shape[0] * 640 / img.shape[1])))
        h = img.shape[0]
        if h > 480:
            img = img[h - 480:]
        return np.vstack([np.zeros((480 - img.shape[0], 640, 3), np.uint8), img]) if h < 480 else img

    def latest(self):
        k = int((time.time() - self.t0) * self.fps)
        if self.files is not None:
            if k >= len(self.files):
                self.done = True
                k = len(self.files) - 1
            return self._raw(cv2.imread(str(self.files[k]))), 0.0
        while self.pos < k:
            ok, f = self.cap.read()
            if not ok:
                self.done = True
                break
            self.frame, self.pos = f, self.pos + 1
        return self._raw(self.frame), 0.0

    def close(self):
        if self.cap is not None:
            self.cap.release()


def network_view(policy, frame):
    """The network's input turned back into a picture (what the model actually sees)."""
    x = preprocess_frame(frame, policy.crop_top, policy.image_size)[0]
    x = x * torch.tensor(IMAGENET_STD)[:, None, None] + torch.tensor(IMAGENET_MEAN)[:, None, None]
    return cv2.cvtColor((x.clamp(0, 1).permute(1, 2, 0).numpy() * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)


_inset = {'img': None, 'n': 0}


def annotate(frame, policy, action, conf, infer_ms, hz, elapsed, duration, hold, probs):
    img = frame.copy()
    shade = img[:policy.crop_top].astype(np.float32)
    img[:policy.crop_top] = (0.35 * shade + 0.65 * 90).astype(np.uint8)
    cv2.line(img, (0, policy.crop_top), (639, policy.crop_top), (0, 255, 255), 1)
    cv2.putText(img, 'cropped (not seen by the network)', (8, policy.crop_top - 8),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)

    if _inset['img'] is None or _inset['n'] % 4 == 0:   # refresh every 4th frame: keeps the loop light
        _inset['img'] = cv2.resize(network_view(policy, frame), (192, 108))
    _inset['n'] += 1
    inset = _inset['img']
    img[8:116, 640 - 200:640 - 8] = inset
    cv2.rectangle(img, (640 - 201, 7), (640 - 7, 117), (255, 255, 255), 1)

    put = lambda s, y, c=(255, 255, 255), sc=0.55: cv2.putText(img, s, (10, y), cv2.FONT_HERSHEY_SIMPLEX, sc, c, 2, cv2.LINE_AA)
    if hold:
        put(f'HOLD: {hold} (flight hovers)', 30, (0, 0, 255), 0.6)
    else:
        put(f'{action_name(action).upper():10s} vx{action[0]:+.2f} vy{action[1]:+.2f} '
            f'vz{action[2]:+.2f} yaw{action[3]:+.0f}', 30, (0, 255, 0), 0.55)
    put(f'p={conf:.2f} infer {infer_ms:4.1f} ms  {hz:4.1f} Hz  t={elapsed:4.1f}/{duration:.0f}s', 55, sc=0.5)

    # top-down arrow (bottom centre): up = forward, left = +vy (the drone's left)
    c = (320, 440)
    cv2.circle(img, c, 46, (40, 40, 40), 2)
    if not hold and (abs(action[0]) > 1e-6 or abs(action[1]) > 1e-6):
        end = (int(c[0] - action[1] / 0.2 * 40), int(c[1] - action[0] / 0.2 * 40))
        cv2.arrowedLine(img, c, end, (0, 255, 0), 4, tipLength=0.3)
    elif not hold:
        cv2.circle(img, c, 6, (0, 255, 0), -1)

    if probs is not None:   # smoothed probability bars for the allowed actions
        A = policy.action_set.numpy()
        idx = [k for k in range(len(A)) if bool(policy.allowed[k])]
        for r, k in enumerate(idx):
            y = 140 + 22 * r
            w = int(150 * float(probs[k]))
            col = (0, 255, 0) if np.allclose(A[k], action) else (200, 200, 200)
            cv2.rectangle(img, (10, y - 12), (10 + w, y + 4), col, -1)
            cv2.putText(img, f'{action_name(A[k]):10s} {float(probs[k]):.2f}', (168, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--checkpoint', '--ckpt', required=True)
    p.add_argument('--camera', type=int, default=0, help='receiver index (camera_test.ipynb Part 1)')
    p.add_argument('--source', help='video file or folder of frames instead of the camera (no hardware)')
    p.add_argument('--duration', type=float, default=60.0, help='seconds')
    p.add_argument('--rate', type=float, default=20.0, help='loop rate (Hz), as in flight')
    p.add_argument('--smooth', type=float, default=0.7, help='EMA, as fly_policy.py --smooth (flight: 0.7)')
    p.add_argument('--hysteresis', type=float, default=0.0, help='as fly_policy.py --hysteresis (0 = off)')
    p.add_argument('--allow', default='', help='as fly_policy.py --allow')
    p.add_argument('--max-frame-age', type=float, default=0.5, help='as fly_policy.py: older = HOLD (stale video)')
    p.add_argument('--device', default='cpu', help='cpu = the flight setting (latency is the real one)')
    p.add_argument('--no-window', action='store_true', help='no preview window (still saves the video)')
    p.add_argument('--frames', action='store_true', help='also save a demo-format folder (images + logs)')
    p.add_argument('--out', help='output folder (default eval_videos/hil/<timestamp>)')
    args = p.parse_args()

    allow = {a.strip() for a in args.allow.split(',') if a.strip()}
    policy = PolicyRunner(args.checkpoint, device=args.device, smooth=args.smooth, allow=allow,
                          hysteresis=args.hysteresis)
    out = Path(args.out) if args.out else ROOT / 'eval_videos' / 'hil' / time.strftime('%Y%m%d_%H%M%S')
    out.mkdir(parents=True, exist_ok=True)

    cam = FileSource(args.source) if args.source else LatestFrameCamera(args.camera)
    for _ in range(3):                      # warm up, as fly_policy does
        policy(cam.latest()[0], {})
    policy.reset()
    if args.source:
        cam.t0 = time.time()
    recorder = FlightRecorder(policy.crop_top, root=out) if args.frames else None
    if recorder:
        recorder.info.update(ckpt=str(args.checkpoint), smooth=args.smooth, hil_dry_run=True)

    vpath = out / 'preview.mp4'
    writer = cv2.VideoWriter(str(vpath), cv2.VideoWriter_fourcc(*'mp4v'), args.rate, (640, 480))
    names = [action_name(a) for a in policy.action_set.numpy()]
    fcsv = open(out / 'steps.csv', 'w', newline='')
    wr = csv.writer(fcsv)
    wr.writerow(['t', 'frame_age', 'hold', 'vx', 'vy', 'vz', 'yaw_rate', 'action', 'conf', 'infer_ms']
                + [f'p_{n}' for n in names])

    print(f"\nDRY RUN (motors never armed). {args.duration:.0f} s; q / esc in the window or Ctrl-C to stop.")
    dt = 1.0 / args.rate
    t_start = last = time.time()
    steps, infer, hz = [], [], args.rate
    stop = 'duration reached'
    try:
        while True:
            t = time.time()
            elapsed = t - t_start
            if elapsed > args.duration:
                break
            if args.source and cam.done:
                stop = 'end of source'
                break
            frame, age = cam.latest()
            hold = ('stale video' if age > args.max_frame_age
                    else 'video static' if frame_is_static(frame) else '')
            if hold:
                action, conf, ms, probs = [0.0, 0.0, 0.0, 0.0], float('nan'), 0.0, None
            else:
                t_inf = time.time()
                action, conf = policy(frame, {})
                ms = 1000 * (time.time() - t_inf)
                infer.append(ms)
                probs = policy.ema.numpy() if policy.config['mode'] == 'classify' else None
                if recorder:
                    recorder.add(frame, NO_STATE, action, conf)
            hz = 0.8 * hz + 0.2 / max(1e-3, t - last)
            last = t
            img = annotate(frame, policy, action, conf, ms, hz, elapsed, args.duration, hold, probs)
            writer.write(img)
            steps.append((elapsed, hold, action))
            wr.writerow([f'{elapsed:.3f}', f'{age:.3f}', hold, *[f'{v:+.3f}' for v in action],
                         '' if hold else action_name(action), f'{conf:.3f}', f'{ms:.1f}']
                        + ([f'{float(v):.3f}' for v in probs] if probs is not None else [''] * len(names)))
            if not args.no_window:
                cv2.imshow('HIL dry run (q / esc = stop)', img)
                if cv2.waitKey(1) & 0xFF in (ord('q'), 27):
                    stop = 'key'
                    break
            time.sleep(max(0.0, dt - (time.time() - t)))
    except KeyboardInterrupt:
        stop = 'Ctrl-C'
    finally:
        writer.release()
        fcsv.close()
        cam.close()
        if recorder:
            recorder.close(args.rate)
        if not args.no_window:
            cv2.destroyAllWindows()

    if not steps:
        print("No steps run.")
        return
    total = steps[-1][0] if len(steps) > 1 else 1.0
    live = [s for s in steps if not s[1]]
    mix = {}
    for _, _, a in live:
        mix[action_name(a)] = mix.get(action_name(a), 0) + 1
    sides = [int(np.sign(a[1])) for _, _, a in live if abs(a[1]) > 1e-6]
    switches = sum(1 for a, b in zip(sides, sides[1:]) if a != b)
    summary = {
        'checkpoint': str(args.checkpoint), 'source': args.source or f'camera {args.camera}', 'stop': stop,
        'seconds': round(total, 2), 'steps': len(steps), 'rate_hz': round(len(steps) / max(total, 1e-6), 2),
        'hold_pct': round(100 * (len(steps) - len(live)) / len(steps), 1),
        'infer_ms_mean': round(float(np.mean(infer)), 2) if infer else None,
        'infer_ms_p95': round(float(np.percentile(infer, 95)), 2) if infer else None,
        'infer_ms_max': round(float(np.max(infer)), 2) if infer else None,
        'action_mix_pct': {k: round(100 * v / max(1, len(live)), 1) for k, v in sorted(mix.items(), key=lambda kv: -kv[1])},
        'side_switches_per_s': round(switches / max(total, 1e-6), 2),
        'smooth': args.smooth, 'hysteresis': args.hysteresis, 'device': args.device,
    }
    json.dump(summary, open(out / 'summary.json', 'w'), indent=2)
    print(f"\nStopped: {stop}. {summary['steps']} steps in {summary['seconds']} s ({summary['rate_hz']} Hz), "
          f"hold {summary['hold_pct']}%")
    if infer:
        print(f"Inference {summary['infer_ms_mean']} ms mean, {summary['infer_ms_p95']} p95, "
              f"{summary['infer_ms_max']} max (budget {1000 / args.rate:.0f} ms)"
              + ("  <-- TOO SLOW for the loop rate" if summary['infer_ms_p95'] > 0.8 * 1000 / args.rate else ''))
    print(f"Actions: {summary['action_mix_pct']}; side switches {summary['side_switches_per_s']}/s")
    print(f"Saved {vpath}, steps.csv, summary.json in {out}")


if __name__ == '__main__':
    main()
