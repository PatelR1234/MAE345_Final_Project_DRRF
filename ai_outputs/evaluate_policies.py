"""
Benchmark many checkpoints on the same held-out frames, clean and under demo-day perturbations.

    python ai_outputs/evaluate_policies.py                                   # every models/*.pt, default sets
    python ai_outputs/evaluate_policies.py models/r3__*.pt models/r6__*.pt   # chosen checkpoints
    python ai_outputs/evaluate_policies.py models/mnv3_all.pt --val-split il_dataset   # dataloader's val split
    python ai_outputs/evaluate_policies.py ... --detail                      # per-class P/R + confusion per ckpt

Test sets (--sets, default both when present):
  train_data/heldout        own demos 8 19 30 41 (merge_demos.py)
  train_data/heldout_other  6 other-team trials: out of distribution for any model not trained with --other.
                            r6 found this set, not our own, agrees with the Dec 12 flights (r3 > r4).
  train_data/heldout_third(_all)  a third group's demos in ANOTHER ROOM (yellow-green wall, "END" box; trials
                            69-85 of raw_drone_recordings_trials_69-91.zip; _all = all 17, plain = the 6 not in thr_* data)
  --val-split DIR           the validation trials create_dataloaders(DIR) holds out (split_trials, 0.2, seed 0)
A checkpoint whose training data contained a set's trials is marked SEEN (from its saved args: `*_all`
folders include the held-out demos, `oth*_all` also the other team's). Its numbers there are not a test.

Frames go through the flight path: saved crop -> padded back to the raw 480-row frame -> (perturbation)
-> dataloader.preprocess_frame with each checkpoint's own crop / image size. On clean frames that is
bit-identical to the dataset's transform (dataloader.py self-check), so this is the val_loader's input.

Metrics (per checkpoint x set x condition):
  loss        cross-entropy vs the pilot's class (classify; no label smoothing) or MSE in ACTION_SCALE units
  acc         argmax == pilot's action (regress: output snapped to the nearest action)
  turn_rec    of frames where the pilot turned (vy != 0 or yaw_rate != 0): % the policy turned at all
  turn_same   ... % it turned the SAME way                     <- straight-flight collapse shows up here
  wrong_way   ... % it turned the OPPOSITE way                 <- what predicted the Dec 12 flights
  fwd_pred / fwd_gt   % of frames flown straight forward, policy vs pilot
  jitter      mean ||(u_t - u_{t-1}) / ACTION_SCALE||^2 between consecutive frames (raw argmax)
  *_flt       the same after the flight settings: action mask + EMA (--smooth, default 0.7), as PolicyRunner
              (regress: snapped to the nearest action). Counted over ALL frames, not only the pole section
              (x < 1.6 m) as overfit_check.py's `opp`, so the numbers are lower than r6's wrong-way.
  mae_vx.. mae_yaw     per-axis MAE (raw units)
  static_hold % frames fly_policy.frame_is_static would treat as static (= hold position in flight)
Conditions: clean | dark, bright (lighting) | hue (120 deg rotation), chswap (red<->blue: recoloured obstacles)
| static (blur + noise + static lines, robust_aug) | scanline (analog 5.8 GHz breakup: sync tearing, interference
lines, snow, interlace, chroma loss; made here, no training augmentation produces it).
Note dark / bright / hue / static come from robust_aug, which `--aug robust` trains on: easier for those models.
Latency: one frame, CPU, batch 1, preprocess_frame + forward (median / p95 over 50 runs) on THIS machine.

Outputs in --out (default training_results/benchmark/<timestamp>/): results.csv (every number),
details.json (per-class P/R, confusion, action distributions), report.md (the printed tables).
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import contextlib
import csv
import io
import json
import time
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
import torch
import torch.nn.functional as F

from dataloader import CrazyflieILDataset, preprocess_frame, split_trials, recorded_crops
from fly_policy import PolicyRunner, frame_is_static, MAX_SPEED, MAX_YAW_RATE
from policy_model import nearest_action_class, denormalize_actions, ACTION_SCALE
from robust_aug import corrupt_bgr, PERTURBATIONS

SCALE = ACTION_SCALE.numpy()


# --------------------------------------------------------------- conditions
def analog_scanlines(img, seed):
    """5.8 GHz analog video breakup on a BGR frame: horizontal sync tearing (bands of rows shifted
    sideways, either way), full-width interference lines, snow, interlace darkening, chroma loss.
    Left/right symmetric in expectation, so it can't favour one steering side."""
    rng = np.random.default_rng(seed)
    h, w = img.shape[:2]
    x = img.astype(np.float32)
    for _ in range(int(rng.integers(2, 5))):                       # sync tearing
        y0, bh = int(rng.integers(0, h)), int(rng.integers(4, max(5, h // 8)))
        x[y0:y0 + bh] = np.roll(x[y0:y0 + bh], int(rng.integers(-40, 41)), axis=1)
    rows = rng.random(h) < 0.05                                    # interference lines
    if rows.any():
        level = rng.choice([25.0, 230.0], size=(int(rows.sum()), 1, 1))
        x[rows] = 0.3 * x[rows] + 0.7 * level
    x += rng.normal(0, 14, x.shape)                                # snow
    x[1::2] *= 0.85                                                # interlace
    x = 0.7 * x + 0.3 * x.mean(2, keepdims=True)                   # chroma loss
    return np.clip(x + 0.5, 0, 255).astype(np.uint8)


CONDITIONS = {
    'clean':    None,
    'dark':     lambda im, s: corrupt_bgr(im, PERTURBATIONS['dark'], s),
    'bright':   lambda im, s: corrupt_bgr(im, PERTURBATIONS['bright'], s),
    'hue':      lambda im, s: corrupt_bgr(im, PERTURBATIONS['recolor'], s),
    'chswap':   lambda im, s: np.ascontiguousarray(im[:, :, ::-1]),
    'static':   lambda im, s: corrupt_bgr(im, PERTURBATIONS['blur_static'], s),
    'scanline': analog_scanlines,
}
GROUPS = {'lighting': ['dark', 'bright'], 'colour': ['hue', 'chswap'], 'static': ['static', 'scanline']}


# ------------------------------------------------------------------- data
def load_set(data_dir, trials=None):
    """Frame list for one test set: (saved image path, recorded crop, pilot action, trial number),
    idle-trimmed exactly like the dataloader."""
    crop = max(recorded_crops(data_dir, trials).values())
    with contextlib.redirect_stdout(io.StringIO()):
        ds = CrazyflieILDataset(data_dir, trial_numbers=trials, crop_top=crop, verbose=False)
    frames = []
    for t, i in sorted(ds.samples):
        tr = ds.trials[t]
        e = tr['data_log'][i]
        frames.append((tr['trial_dir'] / e['image_path'], tr['metadata']['crop_top'],
                       np.array(e['action'], np.float32), tr['trial_number']))
    return frames


def build_inputs(frames, cond, crop_top, image_size, workers=8):
    """[N,3,H,W] float16 network inputs for one condition + per-frame static flag."""
    fn = CONDITIONS[cond]

    def one(k):
        path, rec, _, trial = frames[k]
        saved = cv2.imread(str(path))
        if saved is None:
            raise FileNotFoundError(path)
        if fn is not None:
            saved = fn(saved, trial * 100003 + k)
        raw = np.vstack([np.zeros((rec, saved.shape[1], 3), np.uint8), saved])
        return preprocess_frame(raw, crop_top, image_size)[0].half(), frame_is_static(saved)

    with ThreadPoolExecutor(workers) as ex:
        out = list(ex.map(one, range(len(frames))))
    return torch.stack([o[0] for o in out]), np.array([o[1] for o in out])


# ---------------------------------------------------------------- metrics
def direction(a):
    """+1 / -1 / 0: lateral (vy) side, else yaw side, else straight. a: [N,4]."""
    vy, yaw = a[:, 1], a[:, 3]
    d = np.sign(np.where(np.abs(vy) > 1e-6, vy, 0.0))
    return np.where(d != 0, d, np.sign(np.where(np.abs(yaw) > 1e-6, yaw, 0.0)))


def jitter(u, tid):
    same = tid[1:] == tid[:-1]
    d = ((u[1:] - u[:-1]) / SCALE) ** 2
    return float(d.sum(1)[same].mean()) if same.any() else float('nan')


def turn_stats(pred, gt, prefix=''):
    gd, pd = direction(gt), direction(pred)
    turning = gd != 0
    if not turning.any():
        return {f'turn_rec{prefix}': float('nan'), f'turn_same{prefix}': float('nan'),
                f'wrong_way{prefix}': float('nan')}
    return {f'turn_rec{prefix}': 100 * float((pd[turning] != 0).mean()),
            f'turn_same{prefix}': 100 * float((pd[turning] == gd[turning]).mean()),
            f'wrong_way{prefix}': 100 * float((pd[turning] == -gd[turning]).mean())}


def is_fwd(a):
    return (a[:, 0] > 1e-6) & (np.abs(a[:, 1:]).sum(1) < 1e-6)


def flight_actions(policy, out, tid, smooth):
    """What PolicyRunner would command, frame by frame (EMA reset at each trial start)."""
    A = policy.action_set.numpy()
    acts = np.zeros((len(out), 4), np.float32)
    ema = None
    for k in range(len(out)):
        if k == 0 or tid[k] != tid[k - 1]:
            ema = None
        if policy.config['mode'] == 'classify':
            p = out[k]
            ema = p if ema is None else smooth * ema + (1 - smooth) * p
            acts[k] = A[int(np.where(policy.allowed.numpy(), ema, -1.0).argmax())]
        else:
            ema = out[k] if ema is None else smooth * ema + (1 - smooth) * out[k]
            a = ema.copy()
            a[0] = np.clip(a[0], 0.0, MAX_SPEED)
            a[1] = np.clip(a[1], -MAX_SPEED, MAX_SPEED)
            a[2], a[3] = 0.0, 0.0
            acts[k] = a
    return acts


def evaluate(policy, X, gt, tid, smooth, device):
    """All metrics for one checkpoint on one prepared set/condition."""
    A = policy.action_set
    outs = []
    with torch.no_grad():
        for b in range(0, len(X), 256):
            outs.append(policy.model(X[b:b + 256].to(device).float(), None).float().cpu())
    out = torch.cat(outs)
    gt_t = torch.from_numpy(gt)
    gt_cls = nearest_action_class(gt_t, A)
    m = {}
    if policy.config['mode'] == 'classify':
        m['loss'] = float(F.cross_entropy(out, gt_cls))
        probs = out.softmax(1)
        pred_cls = probs.argmax(1)
        pred = A[pred_cls].numpy()
        cont = pred
        seq_in = probs.numpy()
    else:
        cont = denormalize_actions(out, policy.stats, policy.config).numpy()
        m['loss'] = float((((torch.from_numpy(cont) - gt_t) / ACTION_SCALE) ** 2).mean())
        pred_cls = nearest_action_class(torch.from_numpy(cont), A)
        pred = A[pred_cls].numpy()
        seq_in = cont
    for j, ax in enumerate(['vx', 'vy', 'vz', 'yaw']):
        m[f'mae_{ax}'] = float(np.abs(cont[:, j] - gt[:, j]).mean())
    m['acc'] = 100 * float((pred_cls == gt_cls).float().mean())
    m.update(turn_stats(pred, gt))
    m['fwd_pred'], m['fwd_gt'] = 100 * float(is_fwd(pred).mean()), 100 * float(is_fwd(gt).mean())
    m['jitter'] = jitter(cont, tid)
    m['jitter_pilot'] = jitter(gt, tid)
    flt = flight_actions(policy, seq_in, tid, smooth)
    # a regressor's command is continuous: snap it to the nearest action before asking which way it turns
    flt_cls = A[nearest_action_class(torch.from_numpy(flt), A)].numpy()
    m.update(turn_stats(flt_cls, gt, '_flt'))
    m['jitter_flt'] = jitter(flt, tid)

    K = len(A)
    g, p = gt_cls.numpy(), pred_cls.numpy()
    conf = np.zeros((K, K), int)
    np.add.at(conf, (g, p), 1)
    detail = {'action_set': A.tolist(), 'confusion_rows_pilot_cols_policy': conf.tolist(),
              'precision': [100 * conf[k, k] / conf[:, k].sum() if conf[:, k].sum() else None for k in range(K)],
              'recall': [100 * conf[k, k] / conf[k].sum() if conf[k].sum() else None for k in range(K)],
              'pred_dist': (100 * conf.sum(0) / len(g)).tolist(), 'gt_dist': (100 * conf.sum(1) / len(g)).tolist()}
    return m, detail


def cpu_latency(ckpt, runs=50):
    with contextlib.redirect_stdout(io.StringIO()):
        pol = PolicyRunner(ckpt, device='cpu')
    frame = (np.random.default_rng(0).random((480, 640, 3)) * 255).astype(np.uint8)
    ts = []
    for k in range(runs + 5):
        t = time.perf_counter()
        with torch.no_grad():
            x = preprocess_frame(frame, pol.crop_top, pol.image_size)
            pol.model(x, None)
        if k >= 5:
            ts.append(1000 * (time.perf_counter() - t))
    return float(np.median(ts)), float(np.percentile(ts, 95))


# ------------------------------------------------------------ bookkeeping
def seen_flag(args_saved, set_name, set_dir):
    """'SEEN' if the checkpoint trained on this set's trials, 'in-dist' if on the same source, else ''."""
    data = Path(str(args_saved.get('data', ''))).name
    if set_name == 'heldout':
        return 'SEEN' if data.endswith('_all') else ''
    if set_name == 'heldout_other':
        if 'oth' in data:
            return 'SEEN' if data.endswith('_all') else 'in-dist'
        return ''
    if set_name.startswith('heldout_third'):   # third group (raw_drone_recordings_trials_69-91.zip): another room
        if 'thr' in data:
            return 'SEEN' if data.endswith('_all') or set_name == 'heldout_third_all' else 'in-dist'
        return ''
    if set_name.startswith('val:'):
        same = Path(str(args_saved.get('data', ''))).name == Path(set_dir).name
        if not same:
            return '?'
        if args_saved.get('train_all'):
            return 'SEEN'
        if args_saved.get('val_trials') or args_saved.get('seed', 0) != 0 or args_saved.get('val_fraction', 0.2) != 0.2:
            return '?'
        return ''
    return '?'


def fmt(v, w=6, d=1):
    return f"{v:{w}.{d}f}" if isinstance(v, float) and v == v else f"{'-':>{w}}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('ckpts', nargs='*', help='default: models/*.pt')
    p.add_argument('--sets', nargs='*', default=['train_data/heldout', 'train_data/heldout_other'],
                   help='test-set folders (missing ones are skipped)')
    p.add_argument('--val-split', metavar='DIR', help="also test on create_dataloaders(DIR)'s validation trials")
    p.add_argument('--val-fraction', type=float, default=0.2)
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--conditions', nargs='*', default=list(CONDITIONS), choices=list(CONDITIONS))
    p.add_argument('--smooth', type=float, default=0.7, help='EMA used for the *_flt metrics (flight: 0.7)')
    p.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--no-latency', action='store_true')
    p.add_argument('--detail', action='store_true', help='print per-class P/R + confusion for every ckpt')
    p.add_argument('--out', help='output folder (default training_results/benchmark/<timestamp>)')
    args = p.parse_args()

    ckpts = [Path(c) for c in args.ckpts] or sorted((ROOT / 'models').glob('*.pt'))
    out_dir = Path(args.out) if args.out else ROOT / 'training_results' / 'benchmark' / time.strftime('%Y%m%d_%H%M')
    out_dir.mkdir(parents=True, exist_ok=True)

    sets = []
    for s in args.sets:
        d = Path(s) if Path(s).is_absolute() else ROOT / s
        if d.is_dir():
            sets.append((d.name, d, None))
        else:
            print(f"(skipping missing set {s})")
    if args.val_split:
        d = Path(args.val_split) if Path(args.val_split).is_absolute() else ROOT / args.val_split
        _, val = split_trials(d, args.val_fraction, args.seed)
        sets.append((f'val:{d.name}', d, val))
    if not sets:
        raise SystemExit("no test sets found")

    print(f"Loading {len(ckpts)} checkpoints on {args.device}...")
    policies, saved_args = {}, {}
    for c in ckpts:
        with contextlib.redirect_stdout(io.StringIO()):
            policies[c] = PolicyRunner(c, device=args.device, smooth=args.smooth)
        saved_args[c] = torch.load(c, map_location='cpu', weights_only=False).get('args', {})
        if policies[c].config['state_keys']:
            raise SystemExit(f"{c} takes state input; this benchmark is for image-only policies")

    rows, details = [], {}
    for set_name, set_dir, trials in sets:
        frames = load_set(set_dir, trials)
        gt = np.stack([f[2] for f in frames])
        tid = np.array([f[3] for f in frames])
        print(f"\n== {set_name}: {len(set(tid))} trials, {len(frames)} frames ==")
        groups = {}
        for c, pol in policies.items():   # checkpoints sharing crop / image size share the inputs
            groups.setdefault((pol.crop_top, pol.image_size), []).append(c)
        for cond in args.conditions:
            t0 = time.time()
            for (crop, size), cs in groups.items():
                X, static = build_inputs(frames, cond, crop, size)
                for c in cs:
                    m, det = evaluate(policies[c], X, gt, tid, args.smooth, args.device)
                    m.update(ckpt=c.stem, set=set_name, condition=cond, seen=seen_flag(saved_args[c], set_name, set_dir),
                             mode=policies[c].config['mode'], frames=len(frames), static_hold=100 * float(static.mean()))
                    rows.append(m)
                    details[f'{c.stem}|{set_name}|{cond}'] = det
                del X
            print(f"  {cond:9s} done ({time.time() - t0:.0f} s)")

    lat = {}
    if not args.no_latency:
        print("\nCPU latency (batch 1, preprocess + forward)...")
        torch.set_num_threads(max(1, torch.get_num_threads()))
        for c in ckpts:
            lat[c.stem] = cpu_latency(c)
        for r in rows:
            r['lat_ms'], r['lat_p95_ms'] = lat[r['ckpt']]

    # ------------------------------------------------------------- report
    lines = []
    say = lambda s='': (print(s), lines.append(s))
    get = lambda ck, st, cond: next(r for r in rows if r['ckpt'] == ck and r['set'] == st and r['condition'] == cond)
    w = max(len(c.stem) for c in ckpts) + 1
    for set_name, _, _ in sets:
        say(f"\n### {set_name}: clean")
        say(f"{'checkpoint':{w}s} {'seen':7s} {'loss':>6s} {'acc':>6s} {'turnR':>6s} {'same':>6s} {'wrong':>6s} "
            f"{'fwdP':>6s} {'fwdGT':>6s} {'jit':>6s} | {'sameF':>6s} {'wrongF':>6s} {'jitF':>6s} | {'ms':>5s} {'p95':>5s}")
        for c in ckpts:
            r = get(c.stem, set_name, 'clean')
            say(f"{c.stem:{w}s} {r['seen']:7s} {fmt(r['loss'], 6, 3)} {fmt(r['acc'])} {fmt(r['turn_rec'])} "
                f"{fmt(r['turn_same'])} {fmt(r['wrong_way'])} {fmt(r['fwd_pred'])} {fmt(r['fwd_gt'])} "
                f"{fmt(r['jitter'], 6, 3)} | {fmt(r['turn_same_flt'])} {fmt(r['wrong_way_flt'])} {fmt(r['jitter_flt'], 6, 3)} | "
                f"{fmt(r.get('lat_ms', float('nan')), 5)} {fmt(r.get('lat_p95_ms', float('nan')), 5)}")
        say(f"  pilot jitter {r['jitter_pilot']:.3f}. same/wrong = of pilot-turn frames, % policy turned the same/"
            f"opposite way; F = flight settings (mask + EMA {args.smooth}).")
        conds = [k for k in args.conditions if k != 'clean']
        if conds:
            say(f"\n### {set_name}: robustness (acc / turn_same, raw network; static_hold = % frames flight would hold)")
            gnames = [g for g, ks in GROUPS.items() if all(k in conds for k in ks)]
            sep = ' | ' if gnames else ''
            say(f"{'checkpoint':{w}s} " + ' '.join(f"{k:>13s}" for k in conds)
                + sep + ' '.join(f"{g + ' same':>13s}" for g in gnames))
            for c in ckpts:
                cells = [f"{fmt(get(c.stem, set_name, k)['acc'], 5)} /{fmt(get(c.stem, set_name, k)['turn_same'], 5)}"
                         for k in conds]
                gcells = [fmt(float(np.mean([get(c.stem, set_name, k)['turn_same'] for k in GROUPS[g]])), 13)
                          for g in gnames]
                say(f"{c.stem:{w}s} " + ' '.join(cells) + sep + ' '.join(gcells))
            say("static_hold %: " + ', '.join(f"{k} {get(ckpts[0].stem, set_name, k)['static_hold']:.0f}"
                                               for k in ['clean'] + conds))
        clean = [get(c.stem, set_name, 'clean') for c in ckpts]
        ok = [r for r in clean if r['seen'] != 'SEEN' and r['wrong_way_flt'] == r['wrong_way_flt']]
        if ok:
            ok.sort(key=lambda r: -(r['turn_same_flt'] - r['wrong_way_flt']))
            say(f"\nRanking on {set_name} (not SEEN), by net correct turns = sameF - wrongF (flight settings).")
            say("  Wrong-way alone would reward a model that never turns; COLLAPSE = turns on < half the pilot's turn frames.")
            for r in ok[:15]:
                flag = 'COLLAPSE' if r['turn_rec_flt'] < 50 else ''
                say(f"  {r['ckpt']:{w}s} net {r['turn_same_flt'] - r['wrong_way_flt']:5.1f}  sameF {r['turn_same_flt']:5.1f}"
                    f"  wrongF {r['wrong_way_flt']:5.1f}  {r['seen']:7s} {flag}")

    if args.detail or len(ckpts) <= 3:
        for c in ckpts:
            for set_name, _, _ in sets:
                det = details[f'{c.stem}|{set_name}|clean']
                names = [f"({a[0]:+.1f},{a[1]:+.1f},{a[2]:+.1f},{a[3]:+.0f})" for a in det['action_set']]
                say(f"\n#### {c.stem} on {set_name}, clean: per class (vx, vy, vz, yaw)")
                say(f"{'class':22s} {'prec':>6s} {'recall':>6s} {'pred%':>6s} {'pilot%':>6s}   confusion (rows pilot, cols policy)")
                for k, n in enumerate(names):
                    pr, rc = det['precision'][k], det['recall'][k]
                    say(f"{n:22s} {fmt(pr if pr is not None else float('nan'))} {fmt(rc if rc is not None else float('nan'))} "
                        f"{fmt(det['pred_dist'][k])} {fmt(det['gt_dist'][k])}   "
                        + ' '.join(f"{v:5d}" for v in det['confusion_rows_pilot_cols_policy'][k]))

    keys = ['ckpt', 'set', 'condition', 'seen', 'mode', 'frames', 'loss', 'acc', 'turn_rec', 'turn_same', 'wrong_way',
            'fwd_pred', 'fwd_gt', 'jitter', 'jitter_pilot', 'turn_rec_flt', 'turn_same_flt', 'wrong_way_flt',
            'jitter_flt', 'mae_vx', 'mae_vy', 'mae_vz', 'mae_yaw', 'static_hold', 'lat_ms', 'lat_p95_ms']
    with open(out_dir / 'results.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    json.dump(details, open(out_dir / 'details.json', 'w'))
    (out_dir / 'report.md').write_text("```\n" + '\n'.join(lines) + "\n```\n", encoding='utf-8')
    print(f"\nSaved {out_dir / 'results.csv'}, details.json, report.md")


if __name__ == '__main__':
    main()
