"""Offline checks of fly_policy.py's --stall-land and --hysteresis (the Zenbook can't fly).

  stall:  replays the logged positions of recorded flights (flight_logs/run_*/data_log.json, in git) through
          fly_policy.StallDetector: when and where --stall-land would have landed each one, compared with how
          the flight really ended.
  hyst:   runs fly_policy.PolicyRunner (its real decision code, network outputs precomputed) over held-out demo
          frames with several --hysteresis margins: left<->right flips per 100 steps and agreement with the pilot
          (same-way / wrong-way at frames where the pilot steered, flight mask + EMA). Also over recorded flight
          frames, where there's no pilot: flips only.

  python ai_outputs/fly_options_offline.py stall [--stall-land 2.8] [--runs run_20261213_180351 ...]
  python ai_outputs/fly_options_offline.py hyst --ckpt models/r3__...pt models/r8__...pt [--margins 0 0.1 0.15]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import contextlib
import io
import json

import numpy as np
import torch

import fly_policy
from fly_policy import PolicyRunner, StallDetector
from evaluate_policies import load_set, build_inputs, turn_stats

LOGS = ROOT / 'flight_logs'


# ------------------------------------------------------------------ stall
def replay_stall(run_dir, x_min, dx, window):
    log = json.loads((run_dir / 'data_log.json').read_text())
    meta = json.loads((run_dir / 'metadata.json').read_text())
    if not log:
        return None
    t = np.array([e['timestamp'] for e in log])
    x = np.array([e['state'].get('x', 0.0) for e in log])
    y = np.array([e['state'].get('y', 0.0) for e in log])
    trav = x - x[0]
    det = StallDetector(x_min, dx, window)
    hit = next((k for k in range(len(log)) if det.update(t[k], trav[k])), None)
    flight = meta.get('flight', {})
    # time spent past x_min with no net progress at the end (the dithering the option targets)
    past = np.where(trav >= x_min)[0]
    return {'run': run_dir.name, 'ckpt': Path(str(flight.get('ckpt', '?'))).name[:28],
            'end_t': round(float(t[-1] - t[0]), 1), 'end_x': round(float(trav[-1]), 2), 'end_y': round(float(y[-1]), 2),
            'max_x': round(float(trav.max()), 2),
            's_past': round(float(t[-1] - t[past[0]]), 1) if len(past) else 0.0,
            'stop': str(flight.get('stop_reason', ''))[:30],
            'stall_t': None if hit is None else round(float(t[hit] - t[0]), 1),
            'stall_x': None if hit is None else round(float(trav[hit]), 2),
            'stall_y': None if hit is None else round(float(y[hit]), 2),
            'saved_s': None if hit is None else round(float(t[-1] - t[hit]), 1)}


def cmd_stall(a):
    runs = [LOGS / r for r in a.runs] if a.runs else sorted(LOGS.glob(f'run_{a.prefix}*'))
    rows = [r for r in (replay_stall(d, a.stall_land, a.stall_dx, a.stall_time) for d in runs
                        if (d / 'data_log.json').exists()) if r]
    cols = ['run', 'ckpt', 'end_t', 'end_x', 'end_y', 'max_x', 's_past', 'stall_t', 'stall_x', 'stall_y', 'saved_s', 'stop']
    print(f"--stall-land {a.stall_land} --stall-dx {a.stall_dx} --stall-time {a.stall_time}  "
          f"(x = forward travel since the policy took over; s_past = s spent past {a.stall_land} m)")
    print('  '.join(f'{c:>8s}' if c not in ('run', 'ckpt', 'stop') else f'{c:{20 if c == "run" else 28}s}' for c in cols))
    for r in rows:
        print('  '.join((f'{str(r[c]):>8s}' if c not in ('run', 'ckpt', 'stop') else
                         f'{str(r[c]):{20 if c == "run" else 28}s}') for c in cols))
    n = sum(r['stall_t'] is not None for r in rows)
    print(f"\n{n} / {len(rows)} flights would have landed early on a stall")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(rows, indent=1))


# ------------------------------------------------------------- hysteresis
class Replay(torch.nn.Module):
    """Stands in for the network: returns the next precomputed output."""
    def __init__(self, outs):
        super().__init__()
        self.outs, self.k = outs, 0

    def forward(self, x, s=None):
        o = self.outs[self.k:self.k + 1]
        self.k += 1
        return o


def run_policy(policy, outs, tid, margin, side_penalty=0.0, side_to_diag=0.0):
    """Commands PolicyRunner gives frame by frame (state reset at each trial start)."""
    policy.hysteresis = margin
    policy.side_penalty = side_penalty
    policy.side_to_diag = side_to_diag
    policy.model = Replay(outs)
    acts = np.zeros((len(outs), 4), np.float32)
    real_pre = fly_policy.preprocess_frame
    fly_policy.preprocess_frame = lambda *args, **kw: torch.zeros(1)
    try:
        for k in range(len(outs)):
            if k == 0 or tid[k] != tid[k - 1]:
                policy.reset()
            acts[k] = policy(None, {})[0]
    finally:
        fly_policy.preprocess_frame = real_pre
    return acts


def flips(acts, tid):
    """(direct left<->right flips on consecutive steps, side changes ignoring straight steps) per 100 steps."""
    side = np.sign(np.where(np.abs(acts[:, 1]) > 1e-6, acts[:, 1], 0.0))
    same = tid[1:] == tid[:-1]
    direct = int(((side[1:] * side[:-1] < 0) & same).sum())
    changes, last, lt = 0, 0, None
    for s, t in zip(side, tid):
        if t != lt:
            last, lt = 0, t
        if s:
            changes += int(last != 0 and s != last)
            last = s
    return 100 * direct / len(acts), 100 * changes / len(acts)


def flight_frames(run_dir):
    """Recorded flight frames as (path, crop, dummy action, run index) like load_set's output."""
    log = json.loads((run_dir / 'data_log.json').read_text())
    crop = json.loads((run_dir / 'metadata.json').read_text()).get('crop_top', 110)
    return [(run_dir / e['image_path'], crop, np.zeros(4, np.float32), 0) for e in log
            if (run_dir / e['image_path']).exists()]


def cmd_hyst(a):
    trials = [int(t) for t in a.trials.split(',')] if a.trials else None
    sets = {Path(s).name: load_set(Path(s), trials) for s in a.sets}
    if a.flights:
        fr = []
        for i, d in enumerate(sorted(LOGS.glob(f'run_{a.flights}*'))):
            if (d / 'images').exists():
                fr += [(p, c, act, i) for p, c, act, _ in flight_frames(d)]
        if fr:
            sets[f'flights_{a.flights}'] = fr
    results = []
    for ck in a.ckpt:
        with contextlib.redirect_stdout(io.StringIO()):
            policy = PolicyRunner(ck, device='cpu', smooth=a.smooth)
        net = policy.model.to(a.device)
        for name, frames in sets.items():
            X, _ = build_inputs(frames, 'clean', policy.crop_top, policy.image_size)
            with torch.no_grad():
                outs = torch.cat([net(X[b:b + 256].to(a.device).float(), None).float().cpu()
                                  for b in range(0, len(X), 256)])
            gt = np.stack([f[2] for f in frames])
            tid = np.array([f[3] for f in frames])
            pilot = name.startswith('flights') is False
            for m, sp, sd in [(m, sp, sd) for m in a.margins for sp in a.side_penalties for sd in a.side_to_diags]:
                acts = run_policy(policy, outs, tid, m, sp, sd)
                d, c = flips(acts, tid)
                r = {'ckpt': Path(ck).stem, 'set': name, 'margin': m, 'side_penalty': sp, 'side_to_diag': sd, 'steps': len(acts),
                     'pure_side_pct': round(100 * float(((np.abs(acts[:, 0]) < 1e-6) & (np.abs(acts[:, 1]) > 1e-6)).mean()), 1),
                     'flips_per100': round(d, 2), 'side_changes_per100': round(c, 2),
                     'steer_pct': round(100 * float((np.abs(acts[:, 1]) > 1e-6).mean()), 1)}
                if pilot:
                    ts = turn_stats(acts, gt, '_flt')
                    r.update(same=round(ts['turn_same_flt'], 1), wrong=round(ts['wrong_way_flt'], 1),
                             net=round(ts['turn_same_flt'] - ts['wrong_way_flt'], 1))
                results.append(r)
                print(f"{r['ckpt'][:36]:36s} {name:16s} M={m:<5} P={sp:<4} D={sd:<4} pure side {r['pure_side_pct']:4.1f}%  flips/100 {r['flips_per100']:5.2f}  side changes/100 "
                      f"{r['side_changes_per100']:5.2f}  steer {r['steer_pct']:4.1f}%" +
                      (f"  same {r['same']:5.1f} wrong {r['wrong']:4.1f} net {r['net']:5.1f}" if pilot else ''))
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(results, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('stall')
    s.add_argument('--stall-land', type=float, default=2.8)
    s.add_argument('--stall-dx', type=float, default=0.05)
    s.add_argument('--stall-time', type=float, default=3.0)
    s.add_argument('--runs', nargs='*')
    s.add_argument('--prefix', default='20261213', help='replay every run_<prefix>* when --runs is not given')
    s.add_argument('--out')
    h = sub.add_parser('hyst')
    h.add_argument('--ckpt', nargs='+', required=True)
    h.add_argument('--sets', nargs='+', default=[str(ROOT / 'train_data' / 'heldout'),
                                                  str(ROOT / 'train_data' / 'heldout_expert')])
    h.add_argument('--flights', default='20261210', help="also run on recorded flight frames run_<this>* ('' = skip)")
    h.add_argument('--margins', type=float, nargs='+', default=[0.0, 0.1, 0.15])
    h.add_argument('--smooth', type=float, default=0.7)
    h.add_argument('--side-penalties', type=float, nargs='+', default=[0.0], help='--side-penalty values to try')
    h.add_argument('--side-to-diags', type=float, nargs='+', default=[0.0], help='--side-to-diag values to try')
    h.add_argument('--trials', default='', help='comma list: only these trials of each set (e.g. 8,19,30,41)')
    h.add_argument('--device', default='cpu')
    h.add_argument('--out')
    a = p.parse_args()
    cmd_stall(a) if a.cmd == 'stall' else cmd_hyst(a)


if __name__ == '__main__':
    main()
