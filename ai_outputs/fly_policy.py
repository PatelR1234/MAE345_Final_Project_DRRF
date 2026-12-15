"""
Fly a trained policy on the Crazyflie, in place of the keyboard.

    conda activate mae345-il
    python ai_outputs/fly_policy.py --ckpt checkpoints/policy.pt --dry-run --camera 1     # no drone: camera + model only
    python ai_outputs/fly_policy.py --ckpt checkpoints/policy.pt --group 7 --camera 1     # real flight
    python ai_outputs/fly_policy.py ... --record                                          # also log the flight

Same structure as keyboard_control_IL.py: PID controller + estimator wait, arm,
take off to 0.5 m, 3 s hover (exactly like the demos, whose recording started
after that hover), then the policy runs at 20 Hz until one of:
  * the drone has flown --land-distance forward (default: the demos' mean)
  * --max-time has passed
  * you press 'l' (land) or Ctrl-C (land) or 'esc' (EMERGENCY: cut motors)
  * the camera stops delivering frames

Every frame goes through preprocess_frame with the crop / size saved in the
checkpoint, so the network sees what it was trained on.
"""

import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent  # repo root: dataloader.py, il_dataset/, checkpoints/
sys.path.insert(0, str(ROOT))

import argparse
import collections
import json
import queue
import threading
import time
from datetime import datetime

import cv2
import numpy as np
import torch

from dataloader import preprocess_frame, mean_forward_distance, STATE_KEYS
from policy_model import build_model, select_state, nearest_action_class, denormalize_actions

RECEIVER_FRAME_SIZE = (640, 480)
TAKEOFF_HEIGHT = 0.5
TAKEOFF_VELOCITY = 0.2
MAX_SPEED = 0.2      # m/s, as in the demos
MAX_YAW_RATE = 45.0  # deg/s, as in the demos
STATIC_RATIO = 0.25  # noise / contrast above this = receiver static (good frames <0.2, static 0.3-0.4)
TELEMETRY_TIMEOUT = 1.0  # s without state logs from the drone = radio link lost


def frame_is_static(frame):
    """True if the frame is receiver static (snow) or blank, not a camera picture.
    Static has pixel-level noise that is large relative to the image's overall
    contrast; a blank (lost-signal) frame has almost no contrast. Calibrated on
    flight_logs/run_20261210_162227 (good) and run_20261210_162412 (static)."""
    g = cv2.cvtColor(cv2.resize(frame, (160, 120), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    contrast = float(g.std())
    if contrast < 5.0:
        return True
    noise = float(np.mean(cv2.absdiff(g, cv2.medianBlur(g, 3))))
    return noise / contrast > STATIC_RATIO


# ------------------------------------------------------------------- camera
class LatestFrameCamera:
    """Reads the receiver in a background thread and keeps only the newest frame,
    so the policy never acts on a stale, buffered image."""

    def __init__(self, index):
        self.cap = cv2.VideoCapture(index)
        if not self.cap.isOpened():
            raise RuntimeError(f"Could not open camera {index}")
        ok, frame = self.cap.read()
        if not ok or frame is None:
            raise RuntimeError(f"Camera {index} opened but gave no frame -- is the receiver plugged in, or is another program (the notebook, a camera app) using it?")
        size = (frame.shape[1], frame.shape[0])
        if size != RECEIVER_FRAME_SIZE:
            self.cap.release()
            raise RuntimeError(f"Camera {index} gives {size[0]}x{size[1]}, not the receiver's 640x480 -- "
                               f"probably the built-in camera. Use the index from camera_test.ipynb Part 1.")
        self.frame, self.stamp = frame, time.time()
        self.lock = threading.Lock()
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def _loop(self):
        while self.running:
            ok, frame = self.cap.read()
            if ok and frame is not None:
                with self.lock:
                    self.frame, self.stamp = frame, time.time()
            else:
                time.sleep(0.005)

    def latest(self):
        """(frame, age in seconds)."""
        with self.lock:
            return self.frame, time.time() - self.stamp

    def close(self):
        self.running = False
        self.thread.join(timeout=1.0)
        self.cap.release()


# ------------------------------------------------------------------- policy
class PolicyRunner:
    """Checkpoint -> function from (raw frame, state dict) to a velocity command."""

    def __init__(self, ckpt_path, device='cpu', smooth=0.0, allow=(), commit=0, hysteresis=0.0, side_penalty=0.0,
                 side_to_diag=0.0):
        ckpt = torch.load(ckpt_path, map_location='cpu')
        self.config, self.stats = ckpt['config'], ckpt['stats']
        self.model = build_model(self.config).to(device)
        self.model.load_state_dict(ckpt['model'])
        self.model.eval()
        self.device = device
        self.crop_top = self.stats['crop_top']
        self.image_size = tuple(self.stats['image_size'])
        self.action_set = torch.tensor(self.stats['action_set'], dtype=torch.float32)
        self.smooth = smooth   # EMA weight on the previous output (0 = no smoothing)
        # commit: for this many steps after a sideways move (left/right or a diagonal), the opposite
        # side is masked, so the drone finishes going round a pole instead of flip-flopping (0 = off)
        self.commit = commit
        self.side, self.side_age = 0, 0
        # hysteresis: while the last command moved sideways, a switch to the OTHER side needs its probability
        # to beat the best same-side-or-forward action by more than this margin (0 = off). Forward and
        # same-side choices are never blocked, so unlike --commit it can't hold the drone on one side.
        self.hysteresis = hysteresis
        # side_penalty: subtracted from the smoothed probability of the pure sideways moves (vx = 0, vy != 0)
        # before the pick, so the same-side diagonal wins close calls (0 = off, 1 = never pure sideways).
        # Pure sideways moves are blind (the camera can't see a pole beside the drone) and the models
        # use them 26-41% of flight steps vs ~12% for our pilots.
        self.side_penalty = side_penalty
        # side_to_diag: move this fraction of each pure sideways move's smoothed probability onto the forward
        # diagonal on the same side (1 = never pure sideways). Unlike side_penalty, the dodge stays a dodge:
        # the probability can't leak to straight forward into a pole ahead. Any F >= 0.5 already means pure
        # sideways never beats its own diagonal; below 0.5 it still wins when p_side - p_diag > 2 F p_side.
        self.side_to_diag = side_to_diag
        self.last_side = 0     # sign of the last command's vy (0 = straight)
        self.ema = None

        # Actions the policy may pick. By default only the ones you flew the course
        # with: forward / sideways / diagonals. Climbing, yawing, backing up and
        # hovering in place are masked out unless allowed (--allow ...).
        a = self.action_set
        ok = torch.ones(len(a), dtype=torch.bool)
        if 'vertical' not in allow: ok &= a[:, 2] == 0
        if 'yaw' not in allow:      ok &= a[:, 3] == 0
        if 'backward' not in allow: ok &= a[:, 0] >= 0
        if 'hover' not in allow:    ok &= a.abs().sum(1) > 0
        if not ok.any():
            raise ValueError("the action mask removes every action; use --allow")
        self.allowed = ok
        self.pure_side = (a[:, 0].abs() < 1e-6) & (a[:, 1].abs() > 1e-6)
        # pure sideways index -> allowed forward diagonal on the same side (for side_to_diag)
        self.diag_of = {}
        for i in torch.nonzero(self.pure_side & ok).flatten().tolist():
            same = torch.nonzero(ok & (a[:, 0] > 0) & (a[:, 1] * a[i, 1] > 0) & (a[:, 2] == 0) & (a[:, 3] == 0)).flatten()
            if len(same):
                self.diag_of[i] = int(same[0])
        self.allow = set(allow)
        print(f"Loaded {ckpt_path}: {self.config['arch']} {self.config['mode']}, epoch {ckpt.get('epoch')}, "
              f"val {ckpt.get('val')}")
        print(f"  crop {self.crop_top}, image {self.image_size}, state keys {self.config['state_keys'] or 'none'}")
        print(f"  allowed actions: {[tuple(round(v, 3) + 0.0 for v in x.tolist()) for x in a[ok]]}")

    def state_tensor(self, state):
        s = torch.tensor([[state.get(k, 0.0) for k in STATE_KEYS]], dtype=torch.float32)
        s = (s - self.stats['state_stats']['mean']) / self.stats['state_stats']['std']
        s = select_state(s, self.config)
        return s.to(self.device) if s is not None else None

    @torch.no_grad()
    def __call__(self, frame_bgr, state):
        x = preprocess_frame(frame_bgr, self.crop_top, self.image_size).to(self.device)
        out = self.model(x, self.state_tensor(state)).float().cpu()[0]

        if self.config['mode'] == 'classify':
            probs = out.softmax(0)
            self.ema = probs if self.ema is None else self.smooth * self.ema + (1 - self.smooth) * probs
            ok = self.allowed
            if self.commit and self.side and self.side_age < self.commit:
                ok = ok & ~(self.action_set[:, 1] * self.side < 0)   # block the other side for now
            p = self.ema.masked_fill(~ok, -1.0)
            if self.side_to_diag:
                top = int(p.argmax())
                p = p.clone()
                for i, j in self.diag_of.items():
                    if ok[i] and ok[j]:
                        moved = self.side_to_diag * float(self.ema[i])
                        p[i] -= moved
                        p[j] += moved
                        if self.side_to_diag >= 1:
                            p[i] = -1.0
                if top in self.diag_of and ok[self.diag_of[top]]:
                    # the model wanted a pure sideways dodge: fly it as that or its diagonal, never another move
                    keep = torch.zeros_like(ok)
                    keep[top] = keep[self.diag_of[top]] = True
                    p = p.masked_fill(~keep, -1.0)
            if self.side_penalty:
                p = p - self.side_penalty * self.pure_side.float()
                if not bool((ok & ~self.pure_side).any()):
                    p = self.ema.masked_fill(~ok, -1.0)   # nothing else allowed: ignore the penalty
            i = int(p.argmax())
            vy_all = self.action_set[:, 1]
            if self.hysteresis > 0 and self.last_side and float(vy_all[i]) * self.last_side < 0:
                keep = ok & (vy_all * self.last_side >= 0)      # current side or straight
                if keep.any():
                    j = int(p.masked_fill(~keep, -1.0).argmax())
                    if float(p[i] - p[j]) <= self.hysteresis:
                        i = j
            action = self.action_set[i].clone()
            conf = float(self.ema[i])
            vy = float(action[1])
            new = 0 if abs(vy) < 1e-6 else (1 if vy > 0 else -1)
            self.last_side = new
            if new and new != self.side:       # a new side: start the commitment timer
                self.side, self.side_age = new, 0
            else:                              # same side or straight: the timer runs on
                self.side_age += 1
        else:
            act = denormalize_actions(out[None], self.stats, self.config)[0]
            self.ema = act if self.ema is None else self.smooth * self.ema + (1 - self.smooth) * act
            action = self.ema.clone()
            # same restrictions as the classifier's mask, then clamp to the demo range
            action[0] = action[0].clamp(-MAX_SPEED if 'backward' in self.allow else 0.0, MAX_SPEED)
            action[1:3] = action[1:3].clamp(-MAX_SPEED, MAX_SPEED)
            action[3] = action[3].clamp(-MAX_YAW_RATE, MAX_YAW_RATE)
            if 'vertical' not in self.allow: action[2] = 0.0
            if 'yaw' not in self.allow:      action[3] = 0.0
            conf = float('nan')
        return [float(v) for v in action], conf

    def reset(self):
        """Forget the smoothing / side memory (call before the policy takes over)."""
        self.ema = None
        self.side, self.side_age, self.last_side = 0, 0, 0


class StallDetector:
    """--stall-land: True once forward travel >= x_min and it grew by less than dx over the last `window` s
    (the drone dithering over the box instead of covering the last few cm)."""

    def __init__(self, x_min, dx=0.05, window=3.0):
        self.x_min, self.dx, self.window = x_min, dx, window
        self.hist = collections.deque()   # (t, travelled)

    def update(self, t, travelled):
        self.hist.append((t, travelled))
        while len(self.hist) > 1 and t - self.hist[1][0] >= self.window:
            self.hist.popleft()           # keep the newest sample that is >= window old as the oldest
        t0, x0 = self.hist[0]
        return (self.x_min is not None and travelled >= self.x_min and t - t0 >= self.window
                and travelled - x0 < self.dx)


# -------------------------------------------------------------- flight log
class FlightRecorder:
    """Writes the flight in the same layout as a demo (trial folder), so
    `python analyze_il_data.py flight_logs/run_...` makes the video and plots."""

    def __init__(self, crop_top, root=ROOT / 'flight_logs'):
        self.dir = Path(root) / f"run_{datetime.now():%Y%m%d_%H%M%S}"
        (self.dir / 'images').mkdir(parents=True)
        self.crop_top, self.log, self.t0, self.shape = crop_top, [], time.time(), None
        self.info = {}   # flight settings + outcome, saved into metadata.json (see flight_summary.py)
        self.q = queue.Queue()
        self.thread = threading.Thread(target=self._writer, daemon=True)
        self.thread.start()

    def _writer(self):
        while True:
            item = self.q.get()
            if item is None:
                return
            path, img = item
            cv2.imwrite(str(path), img)

    def add(self, frame, state, action, conf):
        img = frame[self.crop_top:]
        self.shape = list(img.shape)
        name = f"frame_{len(self.log):06d}.jpg"
        self.q.put((self.dir / 'images' / name, img.copy()))
        self.log.append({'timestep': len(self.log), 'timestamp': time.time() - self.t0,
                         'image_path': f"images/{name}", 'state': dict(state),
                         'action': action, 'confidence': conf})

    def close(self, rate_hz):
        self.q.put(None)
        self.thread.join(timeout=5)
        if not self.log:
            return
        json.dump(self.log, open(self.dir / 'data_log.json', 'w'), indent=2)
        duration = self.log[-1]['timestamp'] if len(self.log) > 1 else 1.0
        json.dump({'session_name': self.dir.name, 'total_timesteps': len(self.log), 'duration': duration,
                   'collection_rate_hz': rate_hz, 'crop_top': self.crop_top, 'image_shape': self.shape,
                   'state_variables': STATE_KEYS, 'action_format': ['vx', 'vy', 'vz', 'yaw_rate'],
                   'data_format': 'policy flight log', 'flight': self.info},
                  open(self.dir / 'metadata.json', 'w'), indent=2)
        print(f"Flight log: {self.dir}  (python analyze_il_data.py {self.dir})")


# ------------------------------------------------------------ crazyflie setup
def wait_for_position_estimator(scf, timeout=30.0):
    """Wait until the Kalman variances settle. Gives up after `timeout` s, so a drone
    that connected but sends nothing (dead battery, powered off) can never take off
    later, unattended, when it suddenly converges."""
    from cflib.crazyflie.log import LogConfig
    print('Waiting for estimator to find position...')
    cfg = LogConfig(name='Kalman Variance', period_in_ms=500)
    for v in ('kalman.varPX', 'kalman.varPY', 'kalman.varPZ'):
        cfg.add_variable(v, 'float')
    hist = {v: [1000] * 10 for v in ('kalman.varPX', 'kalman.varPY', 'kalman.varPZ')}
    got = {'n': 0}
    done = threading.Event()

    def cb(ts, data, logconf):
        got['n'] += 1
        for v in hist:
            hist[v].append(data[v])
            hist[v].pop(0)
        if all(max(h) - min(h) < 0.001 for h in hist.values()):
            done.set()

    scf.cf.log.add_config(cfg)
    cfg.data_received_cb.add_callback(cb)
    cfg.start()
    ok = done.wait(timeout)
    cfg.stop()
    if not ok:
        why = ('no data from the drone: battery dead / drone off / radio' if got['n'] == 0
               else 'estimate never settled: is the drone flat and still, flow deck OK?')
        raise SystemExit(f"Estimator not ready after {timeout:.0f} s ({why}). Not taking off.")


def set_PID_controller(scf):
    print('Initializing PID Controller')
    scf.cf.param.set_value('stabilizer.controller', '1')
    scf.cf.param.set_value('kalman.resetEstimation', '1')
    time.sleep(0.1)
    scf.cf.param.set_value('kalman.resetEstimation', '0')
    wait_for_position_estimator(scf)
    time.sleep(0.1)
    print('Estimator converged')


def start_state_logging(scf, state, rate_hz, link=None):
    from cflib.crazyflie.log import LogConfig
    period = int(1000 / rate_hz)
    pos = LogConfig(name='Position', period_in_ms=period)
    for v in ('x', 'y', 'z', 'vx', 'vy', 'vz'):
        pos.add_variable(f'stateEstimate.{v}', 'float')
    att = LogConfig(name='Attitude', period_in_ms=period)
    for v in ('roll', 'pitch', 'yaw'):
        att.add_variable(f'stabilizer.{v}', 'float')
    att.add_variable('pm.vbat', 'float')   # battery voltage, logged for flight_summary.py (not a policy input)

    def cb(ts, data, logconf):
        for k, v in data.items():
            state[k.split('.')[-1]] = v
        if link is not None:
            link['last'] = time.time()   # telemetry is arriving, so the radio link is up

    cfgs = [pos, att]
    if 'info' in scf.cf.log.toc.toc.get('supervisor', {}):   # arming / crash flags (newer firmware)
        sup = LogConfig(name='Supervisor', period_in_ms=period)
        sup.add_variable('supervisor.info', 'uint16_t')
        cfgs.append(sup)
    for cfg in cfgs:
        scf.cf.log.add_config(cfg)
        cfg.data_received_cb.add_callback(cb)
        cfg.start()
    return cfgs


SUPERVISOR_BITS = ['canBeArmed', 'isArmed', 'autoArm', 'canFly', 'isFlying', 'isTumbled', 'isLocked',
                   'isCrashed', 'hlFlying', 'hlTrajFinished', 'hlDisabled']


def supervisor_flags(info):
    """supervisor.info bitfield -> {name: bool} (Crazyflie firmware supervisor)."""
    info = int(info)
    return {n: bool(info >> b & 1) for b, n in enumerate(SUPERVISOR_BITS)}


def supervisor_names(info):
    return ', '.join(n for n, v in supervisor_flags(info).items() if v) or 'no flags'


def emergency_stop(cf, mc):
    """Same as keyboard_control_IL.py: disarm, stop setpoints, stop MotionCommander's thread."""
    print("!!! EMERGENCY STOP - cutting motors !!!")
    cf.platform.send_arming_request(False)
    cf.commander.send_stop_setpoint()
    if mc._thread is not None:
        mc._thread.stop()
        mc._thread = None
    mc._is_flying = False


# ---------------------------------------------------------------- main loop
def control_loop(policy, camera, state, args, send, should_stop, recorder=None):
    """Runs the policy at args.rate Hz. `send(action)` commands the drone;
    `should_stop()` returns a reason string to stop, or None."""
    dt = 1.0 / args.rate
    t_start = time.time()
    x0 = state.get('x', 0.0)
    n, infer_ms = 0, []
    reason = None
    bad_since = None   # when the video went stale or turned to static
    stall = StallDetector(args.stall_land, args.stall_dx, args.stall_time) if args.stall_land else None
    while True:
        t = time.time()
        reason = should_stop()
        if reason:
            break
        if t - t_start > args.max_time:
            reason = f"time limit ({args.max_time:.0f} s)"
            break
        travelled = state.get('x', 0.0) - x0
        if args.land_distance and travelled >= args.land_distance:
            reason = f"reached {travelled:.2f} m forward"
            break
        if stall and stall.update(t, travelled):
            reason = f"stalled near the box at {travelled:.2f} m"
            break

        frame, age = camera.latest()
        problem = ('stale video' if age > args.max_frame_age
                   else 'video static' if frame_is_static(frame) else None)
        if problem:
            send([0.0, 0.0, 0.0, 0.0])  # hold position while the video drops out
            if bad_since is None:
                bad_since = t
                print(f"t={t - t_start:5.1f}s  {problem}: holding position")
            if t - bad_since > 4 * args.max_frame_age:
                reason = f"{problem} for {t - bad_since:.1f} s"
                break
            time.sleep(dt)
            continue
        if bad_since is not None:
            print(f"t={t - t_start:5.1f}s  video back after {t - bad_since:.1f} s")
            bad_since = None

        t_inf = time.time()
        action, conf = policy(frame, state)
        infer_ms.append(1000 * (time.time() - t_inf))
        send(action)
        if recorder:
            recorder.add(frame, state, action, conf)

        if n % 10 == 0:
            print(f"t={t - t_start:5.1f}s  x={travelled:5.2f}m y={state.get('y', 0):5.2f}m  "
                  f"cmd vx={action[0]:+.2f} vy={action[1]:+.2f} vz={action[2]:+.2f} yaw={action[3]:+.0f}  "
                  f"p={conf:.2f}  infer {infer_ms[-1]:.0f} ms")
        n += 1
        time.sleep(max(0.0, dt - (time.time() - t)))

    if infer_ms:
        print(f"Stopped: {reason}. {n} steps, mean inference {np.mean(infer_ms):.1f} ms "
              f"(max {np.max(infer_ms):.1f} ms)")
    return reason


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--ckpt', default=str(ROOT / 'checkpoints' / 'policy.pt'))
    p.add_argument('--group', type=int, help="drone radio channel (not needed with --dry-run)")
    p.add_argument('--camera', type=int, default=0, help="receiver index from camera_test.ipynb Part 1")
    p.add_argument('--rate', type=float, default=20.0, help='control rate (Hz), as in the demos')
    p.add_argument('--max-time', type=float, default=40.0, help='hard time limit on the policy (s)')
    p.add_argument('--land-distance', type=float, default=None,
                   help='land after flying this far forward (m). Default: mean of the demos in --data')
    p.add_argument('--data', default=str(ROOT / 'il_dataset'), help='demo folder, only used for the default --land-distance')
    p.add_argument('--smooth', type=float, default=0.3,
                   help='EMA weight on the previous output, damps flicker between actions (0 = off)')
    p.add_argument('--allow', default='', help='comma list to unmask: vertical,yaw,backward,hover')
    p.add_argument('--commit', type=float, default=0.0,
                   help='seconds after a sideways move during which the opposite side is blocked '
                        '(stops left/right flip-flopping in front of a pole; 0 = off, try 1.0)')
    p.add_argument('--hysteresis', type=float, default=0.0,
                   help='while moving sideways, switch to the other side only if its (smoothed) probability beats '
                        'the best same-side/forward action by more than this (0 = off, try 0.1)')
    p.add_argument('--side-penalty', type=float, default=0.0,
                   help='subtract this from the pure sideways moves\' smoothed probability, so the same-side diagonal '
                        'wins close calls (blind sideways moves hit poles; 0 = off, 1 = never pure sideways)')
    p.add_argument('--side-to-diag', type=float, default=0.0,
                   help='move this fraction of each pure sideways move\'s probability onto the same-side forward diagonal '
                        '(1 = never pure sideways, every dodge flown as a diagonal; 0 = off). Stronger than --side-penalty')
    p.add_argument('--stall-land', type=float, default=None,
                   help='land where it is once past this forward distance (m) and forward progress has stalled '
                        '(less than --stall-dx in --stall-time s): stops dithering over the box. Off by default, try 2.8')
    p.add_argument('--stall-dx', type=float, default=0.05, help='--stall-land: progress below this (m) counts as stalled')
    p.add_argument('--stall-time', type=float, default=3.0, help='--stall-land: over this many seconds')
    p.add_argument('--max-frame-age', type=float, default=0.5, help='hold position if the newest frame is older (s)')
    p.add_argument('--device', default='cpu')
    p.add_argument('--record', action='store_true', help='save the flight to flight_logs/ (same format as a demo)')
    p.add_argument('--dry-run', action='store_true', help='camera + model only, no drone: prints the commands')
    return p.parse_args()


def main():
    args = parse_args()
    torch.set_num_threads(max(1, torch.get_num_threads()))
    allow = {a.strip() for a in args.allow.split(',') if a.strip()}
    policy = PolicyRunner(args.ckpt, device=args.device, smooth=args.smooth, allow=allow,
                          commit=int(round(args.commit * args.rate)), hysteresis=args.hysteresis,
                          side_penalty=args.side_penalty, side_to_diag=args.side_to_diag)

    if args.land_distance is None:
        try:
            args.land_distance = mean_forward_distance(args.data)
            print(f"Landing after {args.land_distance:.2f} m forward (mean of the demos in {args.data})")
        except Exception as e:
            raise SystemExit(f"Couldn't read the demos for --land-distance ({e}); pass --land-distance <m>")

    camera = LatestFrameCamera(args.camera)
    # Warm up (first forward passes are slow) so takeoff isn't followed by a stall
    for _ in range(3):
        policy(camera.latest()[0], {})
    policy.reset()
    recorder = FlightRecorder(policy.crop_top) if args.record else None
    if recorder:
        recorder.info.update(ckpt=str(args.ckpt), mode=policy.config['mode'], smooth=args.smooth,
                             land_distance=args.land_distance, max_time=args.max_time, commit=args.commit,
                             hysteresis=args.hysteresis, side_penalty=args.side_penalty, side_to_diag=args.side_to_diag, stall_land=args.stall_land, stall_dx=args.stall_dx,
                             stall_time=args.stall_time,
                             allow=sorted(allow), group=args.group, camera=args.camera,
                             dry_run=args.dry_run, stop_reason=None)

    stop = {'reason': None}

    def on_key(key):
        try:
            if getattr(key, 'char', None) == 'l':
                stop['reason'] = "'l' pressed"
            elif key == keyboard.Key.esc:
                stop['reason'] = 'ESC'
                stop['estop'] = True
        except Exception:
            pass

    try:
        from pynput import keyboard
        listener = keyboard.Listener(on_press=on_key)
        listener.start()
        print("Keys: 'l' = land now, 'esc' = EMERGENCY STOP (motors off), Ctrl-C = land now")
    except Exception as e:
        listener = None
        print(f"(keyboard listener unavailable: {e}; Ctrl-C still lands)")

    try:
        if args.dry_run:
            print("\nDRY RUN: no drone. Move the camera by hand; Ctrl-C to stop.")
            args.land_distance = None
            try:
                control_loop(policy, camera, {}, args, send=lambda a: None,
                             should_stop=lambda: stop['reason'], recorder=recorder)
            except KeyboardInterrupt:
                print("\nStopped (Ctrl-C)")
            return

        if args.group is None:
            raise SystemExit("--group <radio channel> is required to fly (or use --dry-run)")
        import cflib.crtp
        from cflib.crazyflie import Crazyflie
        from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
        from cflib.positioning.motion_commander import MotionCommander

        cflib.crtp.init_drivers(enable_debug_driver=False)
        uri = f'radio://0/{args.group}/2M'
        state = {k: 0.0 for k in STATE_KEYS}
        link = {'last': time.time()}
        with SyncCrazyflie(uri, cf=Crazyflie(rw_cache=str(ROOT / 'cache'))) as scf:
            print("Connected!")

            def on_link_lost(*a):
                stop['link_lost'] = True
                stop['reason'] = stop['reason'] or 'radio link lost'
            scf.cf.connection_lost.add_callback(on_link_lost)

            set_PID_controller(scf)
            logs = start_state_logging(scf, state, args.rate, link)
            time.sleep(0.3)
            vbat = state.get('vbat')
            if vbat is not None:
                print(f"Battery: {vbat:.2f} V" + ("  <-- LOW: charge / swap before flying" if vbat < 3.7 else ""))
                if recorder:
                    recorder.info['vbat_preflight'] = round(vbat, 3)
            mc = MotionCommander(scf)
            cf = scf.cf
            input("\nDrone flat and still, start position, course clear? Press Enter to take off...")

            def send(a):
                if stop.get('estop'):
                    return
                mc.start_linear_motion(a[0], a[1], a[2], a[3])

            def should_stop():
                quiet = time.time() - link['last']
                if quiet > TELEMETRY_TIMEOUT and not stop['reason']:
                    stop['link_lost'] = True
                    stop['reason'] = f"radio link lost (no telemetry for {quiet:.1f} s)"
                return stop['reason']   # ESC: the finally block below cuts the motors

            try:
                cf.platform.send_arming_request(True)
                time.sleep(1.0)
                if 'info' in state and not supervisor_flags(state['info']).get('isArmed'):
                    print(f"Not armed yet ({supervisor_names(state['info'])}); retrying arming...")
                    cf.platform.send_arming_request(True)
                    time.sleep(1.5)
                    if not supervisor_flags(state['info']).get('isArmed'):
                        stop['reason'] = (f"drone refused to arm: {supervisor_names(state['info'])}. "
                                          "Power-cycle it, set it flat, check props")
                        raise RuntimeError(stop['reason'])
                print("Taking off...")
                mc.take_off(TAKEOFF_HEIGHT, velocity=TAKEOFF_VELOCITY)
                print("Hovering 3 s (as in the demos)...")
                time.sleep(3.0)
                if state.get('z', 0.0) < 0.6 * TAKEOFF_HEIGHT and not stop['reason']:
                    stop['reason'] = (f"did not take off (height {state.get('z', 0.0):.2f} m): "
                                      "check props / motors / battery")
                if should_stop():
                    print(f"Not starting the policy: {stop['reason']}")
                else:
                    print("Policy in control")
                    reason = control_loop(policy, camera, state, args, send, should_stop, recorder)
                    if recorder:
                        recorder.info['stop_reason'] = reason
            except RuntimeError as e:
                print(f"Aborted: {e}")
            except KeyboardInterrupt:
                print("\nCtrl-C")
                if recorder:
                    recorder.info['stop_reason'] = 'Ctrl-C'
            finally:
                if recorder:
                    recorder.info['stop_reason'] = recorder.info['stop_reason'] or stop['reason']
                    recorder.info['link_lost'] = bool(stop.get('link_lost'))
                    recorder.info['estop'] = bool(stop.get('estop'))
                if stop.get('estop'):
                    emergency_stop(cf, mc)
                elif stop.get('link_lost'):
                    # Nothing reaches the drone; its firmware stops the motors once
                    # setpoints stop arriving. Try a disarm in case the link comes back.
                    print("Radio link lost: can't command a landing. The drone's watchdog cuts the motors.")
                    try:
                        emergency_stop(cf, mc)
                    except Exception:
                        pass
                else:
                    print("Landing...")
                    try:
                        mc.start_linear_motion(0, 0, 0, 0)
                        time.sleep(0.3)
                        mc.land()
                    except Exception as e:
                        print(f"Land failed ({e}); cutting motors")
                        emergency_stop(cf, mc)
                try:
                    cf.platform.send_arming_request(False)
                    for cfg in logs:
                        cfg.stop()
                except Exception as e:
                    print(f"(cleanup after flight failed: {e})")
    finally:
        if recorder:
            recorder.close(args.rate)
        if listener:
            listener.stop()
        camera.close()
        print("Done!")


if __name__ == '__main__':
    main()
