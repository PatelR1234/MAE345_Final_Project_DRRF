"""
Fly a frozen-backbone policy checkpoint closed loop (same flight setup as keyboard_control_IL.py).

    python ai_outputs/frozen/fly_policy.py --ckpt checkpoints/frozen__dinov2_b21t3_s0.pt --group 3 --camera 0 \
        --goal-x 3.15 --max-time 50 --record

Run from a Terminal that has Input Monitoring + Accessibility (macOS), or the keys below don't work.
Sequence (keyboard_control_IL.py / F2026 labs): connect radio://0/<group>/2M -> PID controller + Kalman reset ->
wait until the Flow-deck estimator's position variance settles (30 s timeout) -> send_arming_request(True) ->
take off 0.5 m -> 3 s hover (the demos start from this hover) -> policy at 20 Hz: latest receiver frame ->
dataloader.preprocess_frame(frame, ckpt crop, ckpt image size) -> model -> flight mask (forward / sideways /
diagonals only) + EMA (--smooth) -> MotionCommander.start_linear_motion(vx, vy, vz, yaw_rate).
Stops (then lands + disarms): stateEstimate.x travelled >= --goal-x (the goal box), --max-time, 'l', Ctrl+C,
video stale > 2 s, telemetry lost > 1 s, height < 0.3 m after takeoff. 'esc' = EMERGENCY motor cut (drops).
The video is held (hover) while it is stale > 0.5 s.
--record saves the flight in demo format (trial_XX/images/*.jpg, data_log.json, metadata.json with crop_top) into
--out, so analyze_il_data.py works on it: `python analyze_il_data.py --data flight_logs/frozen --trial N`.
--dry-run: everything except connecting / flying (camera + model + loop timing only).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent if (HERE.parent.parent / 'dataloader.py').exists() else HERE
sys.path[:0] = [str(ROOT), str(HERE)]

import argparse
import json
import logging
import threading
import time

import cv2
import numpy as np
import torch

from dataloader import preprocess_frame
from frozen_model import load_checkpoint, flight_mask, action_name, pick_device

TAKEOFF_HEIGHT = 0.5
VELOCITY = 0.2
logging.basicConfig(level=logging.ERROR)


class Camera:
    """Background reader keeping only the newest frame (no queue lag at 20 Hz)."""

    def __init__(self, index):
        self.cap = cv2.VideoCapture(index)
        ok, f = self.cap.read()
        if not ok or f.shape[:2] != (480, 640):
            raise SystemExit(f'camera {index}: expected 640x480 receiver frames, got {None if not ok else f.shape}')
        self.frame, self.t = f, time.time()
        self.running = True
        self.th = threading.Thread(target=self._loop, daemon=True)
        self.th.start()

    def _loop(self):
        while self.running:
            ok, f = self.cap.read()
            if ok:
                self.frame, self.t = f, time.time()

    def get(self):
        return self.frame, time.time() - self.t

    def close(self):
        self.running = False
        self.th.join(timeout=1)
        self.cap.release()


class Recorder:
    """keyboard_control_IL.py's trial_XX format: images/frame_XXXXXX.jpg (cropped), data_log.json, metadata.json."""

    def __init__(self, out, crop, camera, extra):
        out = Path(out)
        out.mkdir(parents=True, exist_ok=True)
        nums = [int(d.name.split('_')[1]) for d in out.glob('trial_*') if d.name.split('_')[1].isdigit()]
        self.num = max(nums, default=0) + 1
        self.dir = out / f'trial_{self.num:02d}'
        (self.dir / 'images').mkdir(parents=True)
        self.crop, self.camera, self.extra = crop, camera, extra
        self.log, self.t0, self.shape = [], time.time(), None

    def add(self, frame, state, action):
        img = frame[self.crop:]
        self.shape = list(img.shape)
        name = f'frame_{len(self.log):06d}.jpg'
        cv2.imwrite(str(self.dir / 'images' / name), img)
        self.log.append({'timestep': len(self.log), 'timestamp': time.time() - self.t0,
                         'image_path': f'images/{name}', 'state': dict(state), 'action': list(action)})

    def save(self, reason):
        json.dump(self.log, open(self.dir / 'data_log.json', 'w'), indent=2)
        meta = {'session_name': self.dir.name, 'trial_number': self.num, 'total_timesteps': len(self.log),
                'duration': time.time() - self.t0, 'collection_rate_hz': 20.0, 'camera_index': self.camera,
                'crop_top': self.crop, 'image_shape': self.shape,
                'state_variables': list(self.log[0]['state']) if self.log else [],
                'action_format': ['vx', 'vy', 'vz', 'yaw_rate'], 'stop_reason': reason, 'flight': self.extra,
                'data_format': 'policy flight: synchronized state, commanded action, observation at a fixed timestep'}
        json.dump(meta, open(self.dir / 'metadata.json', 'w'), indent=2)
        print(f'Recorded {len(self.log)} steps -> {self.dir}')


class Policy:
    def __init__(self, ckpt, device, smooth):
        self.model, ck = load_checkpoint(ckpt, device)
        self.device, self.smooth = device, smooth
        self.crop, self.size = ck['stats']['crop_top'], tuple(ck['stats']['image_size'])
        self.aset = torch.tensor(ck['stats']['action_set'], dtype=torch.float32)
        self.mask = flight_mask(ck['stats']['action_set']).float()
        self.names = [action_name(a) for a in ck['stats']['action_set']]
        self.ema = None

    @torch.no_grad()
    def __call__(self, frame):
        p = self.model(preprocess_frame(frame, self.crop, self.size).to(self.device)).float().softmax(1)[0].cpu()
        self.ema = p if self.ema is None else self.smooth * self.ema + (1 - self.smooth) * p
        k = int((self.ema * self.mask).argmax())
        return self.aset[k].tolist(), self.names[k]


def wait_for_position_estimator(scf, timeout=30.0):
    from cflib.crazyflie.log import LogConfig
    from cflib.crazyflie.syncLogger import SyncLogger
    print('Waiting for estimator to find position...')
    lc = LogConfig(name='Kalman Variance', period_in_ms=500)
    for v in ('kalman.varPX', 'kalman.varPY', 'kalman.varPZ'):
        lc.add_variable(v, 'float')
    hist = {v: [1000.0] * 10 for v in ('kalman.varPX', 'kalman.varPY', 'kalman.varPZ')}
    t0 = time.time()
    with SyncLogger(scf, lc) as logger:
        for entry in logger:
            for v in hist:
                hist[v] = hist[v][1:] + [entry[1][v]]
            if all(max(h) - min(h) < 0.001 for h in hist.values()):
                return True
            if time.time() - t0 > timeout:
                return False


def set_pid_controller(scf):
    print('Initializing PID Controller')
    scf.cf.param.set_value('stabilizer.controller', '1')
    scf.cf.param.set_value('kalman.resetEstimation', '1')
    time.sleep(0.1)
    scf.cf.param.set_value('kalman.resetEstimation', '0')
    if not wait_for_position_estimator(scf):
        raise SystemExit('Estimator did not settle in 30 s: reseat the drone on turf (not tape), wait 5 s, retry')
    time.sleep(0.1)
    print('Estimator converged')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--ckpt', required=True)
    p.add_argument('--group', type=int, required=True, help='radio channel: radio://0/<group>/2M')
    p.add_argument('--camera', type=int, default=0)
    p.add_argument('--goal-x', type=float, default=3.15, help='land once stateEstimate.x travelled >= this (m)')
    p.add_argument('--max-time', type=float, default=50.0)
    p.add_argument('--smooth', type=float, default=0.7)
    p.add_argument('--rate', type=float, default=20.0)
    p.add_argument('--device', default='auto')
    p.add_argument('--record', action='store_true')
    p.add_argument('--out', default=str(ROOT / 'flight_logs' / 'frozen'))
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args()

    device = pick_device(args.device)
    policy = Policy(args.ckpt, device, args.smooth)
    cam = Camera(args.camera)
    for _ in range(3):                                         # warm-up + latency check
        t = time.perf_counter()
        policy(cam.get()[0])
    lat = 1000 * (time.perf_counter() - t)
    policy.ema = None
    print(f'{args.ckpt} on {device}: {lat:.0f} ms / frame{"  WARNING: over the 50 ms budget" if lat > 50 else ""}')

    stop = {'reason': None, 'cut': False}
    from pynput import keyboard

    def on_press(key):
        if key == keyboard.Key.esc:
            stop['reason'], stop['cut'] = 'esc (motor cut)', True
        elif getattr(key, 'char', None) == 'l':
            stop['reason'] = "'l' pressed"
    listener = keyboard.Listener(on_press=on_press)
    listener.start()

    period = 1.0 / args.rate
    if args.dry_run:
        print("Dry run: no radio. 'l' or Ctrl+C to stop.")
        t0 = time.time()
        try:
            while stop['reason'] is None and time.time() - t0 < args.max_time:
                ts = time.time()
                frame, age = cam.get()
                (vx, vy, vz, yaw), name = policy(frame)
                print(f'\r{name:>12s} vx {vx:+.2f} vy {vy:+.2f}  video age {age * 1000:.0f} ms   ', end='', flush=True)
                time.sleep(max(0.0, period - (time.time() - ts)))
        except KeyboardInterrupt:
            pass
        cam.close()
        print()
        return

    import cflib.crtp
    from cflib.crazyflie import Crazyflie
    from cflib.crazyflie.log import LogConfig
    from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
    from cflib.positioning.motion_commander import MotionCommander

    cflib.crtp.init_drivers()
    uri = f'radio://0/{args.group}/2M'
    state = {k: 0.0 for k in ('x', 'y', 'z', 'vx', 'vy', 'vz', 'roll', 'pitch', 'yaw')}
    last_tel = [time.time()]

    def on_log(ts, data, conf):
        for k, v in data.items():
            state[k.split('.')[-1]] = v
        last_tel[0] = time.time()

    rec = None
    with SyncCrazyflie(uri, cf=Crazyflie(rw_cache='./cache')) as scf:
        print(f'Connected to {uri}')
        set_pid_controller(scf)
        ms = int(1000 / args.rate)
        pos = LogConfig(name='Position', period_in_ms=ms)
        for v in ('x', 'y', 'z', 'vx', 'vy', 'vz'):
            pos.add_variable(f'stateEstimate.{v}', 'float')
        att = LogConfig(name='Attitude', period_in_ms=ms)
        for v in ('roll', 'pitch', 'yaw'):
            att.add_variable(f'stabilizer.{v}', 'float')
        for lc in (pos, att):
            scf.cf.log.add_config(lc)
            lc.data_received_cb.add_callback(on_log)
            lc.start()
        time.sleep(0.5)

        mc = MotionCommander(scf)
        cf = scf.cf
        print('Arming...')
        cf.platform.send_arming_request(True)
        time.sleep(1.0)
        x0 = None
        try:
            print('Taking off...')
            mc.take_off(TAKEOFF_HEIGHT, velocity=VELOCITY)
            print('Hovering 3 s (as in the demos)...')
            time.sleep(3.0)
            if state['z'] < 0.3:
                raise RuntimeError(f"height {state['z']:.2f} m after takeoff (< 0.3 m)")
            x0 = state['x']
            if args.record:
                rec = Recorder(args.out, policy.crop, args.camera,
                               {'ckpt': args.ckpt, 'smooth': args.smooth, 'goal_x': args.goal_x,
                                'max_time': args.max_time, 'group': args.group})
            print(f"Policy flying ({args.rate:g} Hz). 'l' / Ctrl+C = land, esc = motor cut.")
            t0 = time.time()
            while stop['reason'] is None:
                ts = time.time()
                frame, age = cam.get()
                if age > 2.0:
                    stop['reason'] = f'video stale {age:.1f} s'
                    break
                if time.time() - last_tel[0] > 1.0:
                    stop['reason'] = 'telemetry lost > 1 s (radio link)'
                    break
                if age > 0.5:
                    action, name = [0.0, 0.0, 0.0, 0.0], 'hold (stale video)'
                else:
                    action, name = policy(frame)
                mc.start_linear_motion(*action)
                if rec is not None:
                    rec.add(frame, state, action)
                travelled = state['x'] - x0
                print(f'\r{name:>18s}  x {travelled:5.2f} m  z {state["z"]:.2f}  t {ts - t0:4.1f} s   ', end='', flush=True)
                if travelled >= args.goal_x:
                    stop['reason'] = f'goal: {travelled:.2f} m forward'
                elif ts - t0 >= args.max_time:
                    stop['reason'] = f'max time {args.max_time:g} s'
                time.sleep(max(0.0, period - (time.time() - ts)))
        except KeyboardInterrupt:
            stop['reason'] = 'Ctrl+C'
        except Exception as e:
            stop['reason'] = f'error: {e}'
        finally:
            print(f"\nStop: {stop['reason']}")
            if stop['cut']:
                cf.platform.send_arming_request(False)
                cf.commander.send_stop_setpoint()
                if mc._thread is not None:
                    mc._thread.stop()
                    mc._thread = None
                mc._is_flying = False
            else:
                print('Landing...')
                mc.land()
                cf.platform.send_arming_request(False)
            if rec is not None:
                rec.save(stop['reason'])
            for lc in (pos, att):
                lc.stop()
    cam.close()
    listener.stop()


if __name__ == '__main__':
    main()
