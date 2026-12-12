"""Render synthetic demos and corrupted held-out demos with robust_aug.py.

    python ai_outputs/make_synthetic.py --variants 2          # synthetic_data/v1, v2 (+ heldout perturbed sets)
    python ai_outputs/make_synthetic.py --heldout-only        # only train_data/heldout_<perturbation>/
    python ai_outputs/make_synthetic.py --unseen              # only train_data/heldout_u_<name>/ (unseen_corrupt.py)

Synthetic demos (synthetic_data/v<k>/trial_<k*1000 + n>): every staff demo n (1..38) and every own demo
(trial 100+n, cleaned like merge_demos.py: no mid-flight hover / backward steps), re-rendered under ONE
random scene for the whole flight (robust_aug.sample_scene: room light, contrast, white balance,
recoloured obstacles, a shadow / spotlight / gradient, lens distortion / camera tilt, blur, video noise).
Same states, same actions, same timing: only the pictures change, so it's a new demo of the same flight
in another room. Held-out own demos (8 19 30 41) are never used, so scores stay fair.
Add them to a training folder with merge_demos.py --synthetic synthetic_data/v1 ...

Held-out perturbed sets (train_data/heldout_<name>/): the held-out demos (train_data/heldout, from
merge_demos.py) under each fixed corruption in robust_aug.PERTURBATIONS, for score_heldout.py.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'ai_outputs'))

import argparse
import json
import shutil
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
import torch

from merge_demos import clean_own, trials_in, DEFAULT_HOLDOUT


def render_trial(job):
    src_dir, log, meta, dst, params, seed = job
    import robust_aug       # in the worker
    import unseen_corrupt
    torch.set_num_threads(1)
    (dst / 'images').mkdir(parents=True, exist_ok=True)
    out_log = []
    for j, e in enumerate(log):
        img = cv2.imread(str(Path(src_dir) / e['image_path']))
        if img is None:
            continue
        name = f"images/frame_{j:06d}.jpg"
        if isinstance(params, str):     # 'unseen:<name>': a corruption from unseen_corrupt.py
            out = unseen_corrupt.UNSEEN[params.split(':', 1)[1]](img)
        else:
            out = robust_aug.corrupt_bgr(img, params, seed=seed * 100003 + j)
        cv2.imwrite(str(dst / name), out,
                    [cv2.IMWRITE_JPEG_QUALITY, 90])
        out_log.append(dict(e, image_path=name))
    json.dump(out_log, open(dst / 'data_log.json', 'w'))
    json.dump(dict(meta, synthetic_from=str(src_dir), synthetic_scene=params, total_timesteps=len(out_log)),
              open(dst / 'metadata.json', 'w'), indent=2, default=float)
    return dst.name, len(out_log)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--variants', type=int, default=2, help='synthetic copies of every demo (v1..vK)')
    p.add_argument('--first-variant', type=int, default=1)
    p.add_argument('--staff', default=str(ROOT / 'il_dataset'))
    p.add_argument('--own', default=str(ROOT / 'imitation_data'))
    p.add_argument('--out', default=str(ROOT / 'synthetic_data'))
    p.add_argument('--heldout', default=str(ROOT / 'train_data' / 'heldout'))
    p.add_argument('--heldout-only', action='store_true')
    p.add_argument('--unseen', action='store_true', help='only the held-out demos under unseen_corrupt.UNSEEN')
    p.add_argument('--workers', type=int, default=12)
    args = p.parse_args()
    import robust_aug

    jobs = []
    if not (args.heldout_only or args.unseen):
        for k in range(args.first_variant, args.first_variant + args.variants):
            vdir = Path(args.out) / f'v{k}'
            if vdir.exists():
                shutil.rmtree(vdir)
            rng = np.random.RandomState(1000 + k)
            for n, d in trials_in(args.staff):
                if (d / 'data_log.json').exists() and (d / 'metadata.json').exists():
                    jobs.append((d, json.load(open(d / 'data_log.json')), json.load(open(d / 'metadata.json')),
                                 vdir / f'trial_{k * 1000 + n}', robust_aug.sample_scene(rng), k * 1000 + n))
            for n, d in trials_in(args.own):
                if n in DEFAULT_HOLDOUT or not (d / 'data_log.json').exists() or not (d / 'metadata.json').exists():
                    continue
                log, _, _ = clean_own(json.load(open(d / 'data_log.json')))
                if log:
                    jobs.append((d, log, json.load(open(d / 'metadata.json')),
                                 vdir / f'trial_{k * 1000 + 100 + n}', robust_aug.sample_scene(rng), k * 1000 + 100 + n))
    if args.unseen:
        import unseen_corrupt
        sets = {f'u_{n}': f'unseen:{n}' for n in unseen_corrupt.UNSEEN}
    else:
        sets = robust_aug.PERTURBATIONS
    for name, params in sets.items():
        hdir = Path(args.heldout).parent / f'heldout_{name}'
        if hdir.exists():
            shutil.rmtree(hdir)
        for n, d in trials_in(args.heldout):
            log = json.load(open(d / 'data_log.json'))
            # held-out logs point at the original images through relative paths: resolve them here
            log = [dict(e, image_path=str((d / e['image_path']).resolve())) for e in log]
            jobs.append(('/', log, json.load(open(d / 'metadata.json')), hdir / d.name, params, n))

    print(f"{len(jobs)} trials to render with {args.workers} workers ...", flush=True)
    total = 0
    with ProcessPoolExecutor(args.workers) as ex:
        for name, n in ex.map(render_trial, jobs):
            total += n
    print(f"done: {total} frames")


if __name__ == '__main__':
    main()
