"""Build one training folder from the staff demos + our own demos, without copying images.

    python ai_outputs/merge_demos.py --out train_data/comb_3 --own-repeat 3     # staff + own x3
    python ai_outputs/merge_demos.py --out train_data/own_1 --staff none        # own demos only
    python ai_outputs/merge_demos.py --out train_data/comb_3_all --own-repeat 3 --holdout   # finals: no held-out
    python ai_outputs/merge_demos.py --out train_data/syn1 --synthetic synthetic_data/v1  # + synthetic demos
    python ai_outputs/merge_demos.py --out train_data/oth_1 --other other_team_data         # + another team's demos

Another team's demos (--other, Dec 12 2026: all_traj.zip -> other_team_data/, same room and goal box, other pole
layouts / colours): trial N becomes 7000+N (copies 8000+N, ... with --other-repeat), cleaned like ours.
--other-holdout trials (default OTHER_HOLDOUT) go to --other-heldout-out (train_data/heldout_other/) for scoring;
--other-exclude (default 26 33: position estimate failed, static at the end / estimate froze) are skipped.

train.py reads one --data folder and takes trial numbers from folder names, so:
  * staff trials keep their numbers 1..38 (from --staff, default il_dataset/), logs unchanged;
  * own trial N (from --own, default imitation_data/) becomes trial 100+N; with --own-repeat R the
    copies are 200+N, 300+N, ... (oversampling: the same frames are seen R times per epoch);
  * own trials in --holdout (default 8 19 30 41: same for every policy, so scores compare) are left
    out and written to --heldout-out (default train_data/heldout/) as trial 100+N for scoring.
    `--holdout` with no numbers = hold nothing out (final models).
Own demos are cleaned on the way (the recordings themselves are never modified):
  * mid-flight idle steps (no key held between the first and last command) are dropped: hover is
    masked in flight, so pauses only teach a class the drone never uses;
  * backward steps (vx < 0) are dropped for the same reason.
Leading/trailing idle stays (the dataloader trims it). Trials without data_log.json (incomplete
recordings: trial_01, trial_22) and --exclude'd ones are skipped.
Each merged data_log.json points at the original images through a relative image_path, so a folder
costs a few MB. Re-run it if il_dataset/ or imitation_data/ move.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

import argparse
import json
import os
import shutil

DEFAULT_HOLDOUT = [8, 19, 30, 41]
OTHER_HOLDOUT = [5, 15, 24, 40, 50, 57]     # both sessions, centred and off-centre starts, several layouts
OTHER_EXCLUDE = [26, 33]


def image_ref(target, trial_dir):
    """Path to `target` as seen from `trial_dir`: relative if possible, else absolute."""
    try:
        return Path(os.path.relpath(target, trial_dir)).as_posix()
    except ValueError:          # Windows: different drives
        return Path(target).resolve().as_posix()


def write_trial(src, dst, log, meta):
    dst.mkdir(parents=True)
    log = [dict(e, image_path=image_ref(src / e['image_path'], dst)) for e in log]
    json.dump(log, open(dst / 'data_log.json', 'w'))
    json.dump(dict(meta, merged_from=str(src), total_timesteps=len(log)),
              open(dst / 'metadata.json', 'w'), indent=2)


def clean_own(log):
    """Drop mid-flight idle and backward steps. Returns (log, n_idle_dropped, n_backward_dropped)."""
    moving = [i for i, e in enumerate(log) if any(a != 0 for a in e['action'])]
    if not moving:
        return [], 0, 0
    first, last = moving[0], moving[-1]
    out, n_idle, n_back = [], 0, 0
    for i, e in enumerate(log):
        if not any(a != 0 for a in e['action']) and first < i < last:
            n_idle += 1
        elif e['action'][0] < 0:
            n_back += 1
        else:
            out.append(e)
    return out, n_idle, n_back


def trials_in(folder):
    folder = Path(folder)
    if not folder.is_dir():
        return []
    return sorted((int(d.name.split('_')[1]), d) for d in folder.iterdir()
                  if d.is_dir() and d.name.startswith('trial_'))


def resolve(path):
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--out', required=True, help='e.g. train_data/comb_3 (replaced if it exists)')
    p.add_argument('--staff', default=str(ROOT / 'il_dataset'), help="staff demo folder, or 'none'")
    p.add_argument('--own', default=str(ROOT / 'imitation_data'))
    p.add_argument('--own-repeat', type=int, default=1, help='copies of each own demo (oversampling)')
    p.add_argument('--holdout', type=int, nargs='*', default=DEFAULT_HOLDOUT,
                   help='own trial numbers kept out of training; give the flag alone to hold none out')
    p.add_argument('--heldout-out', default=str(ROOT / 'train_data' / 'heldout'))
    p.add_argument('--exclude', type=int, nargs='*', default=[], help='own trial numbers to skip entirely')
    p.add_argument('--synthetic', nargs='*', default=[],
                   help='synthetic_data/v<k> folders (make_synthetic.py) to add as they are (trial k*1000+n)')
    p.add_argument('--other', default=None, help="another team's demo folder (e.g. other_team_data)")
    p.add_argument('--other-repeat', type=int, default=1)
    p.add_argument('--other-holdout', type=int, nargs='*', default=OTHER_HOLDOUT,
                   help='give the flag alone to hold none out')
    p.add_argument('--other-exclude', type=int, nargs='*', default=OTHER_EXCLUDE)
    p.add_argument('--other-heldout-out', default=str(ROOT / 'train_data' / 'heldout_other'))
    args = p.parse_args()

    out = resolve(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    held = resolve(args.heldout_out)

    n_staff = 0
    if args.staff.lower() != 'none':
        staff = resolve(args.staff)
        if not trials_in(staff) and (staff / 'il_dataset').is_dir():
            staff = staff / 'il_dataset'          # zip unpacked one level too deep
        for n, d in trials_in(staff):
            if (d / 'data_log.json').exists() and (d / 'metadata.json').exists():
                write_trial(d, out / f'trial_{n:02d}', json.load(open(d / 'data_log.json')),
                            json.load(open(d / 'metadata.json')))
                n_staff += 1
        if n_staff == 0:
            sys.exit(f"No staff trials in {staff}. Download il_dataset (README link) or pass --staff none.")

    n_own, held_written, dropped_idle, dropped_back = 0, [], 0, 0
    for n, d in trials_in(resolve(args.own)):
        if n in args.exclude:
            continue
        if not (d / 'data_log.json').exists() or not (d / 'metadata.json').exists():
            print(f"  own trial {n}: incomplete recording (no data_log.json / metadata.json), skipped")
            continue
        meta = json.load(open(d / 'metadata.json'))
        log, n_idle, n_back = clean_own(json.load(open(d / 'data_log.json')))
        if not log:
            continue
        dropped_idle += n_idle
        dropped_back += n_back
        if n in args.holdout:
            dst = held / f'trial_{100 + n}'
            if dst.exists():
                shutil.rmtree(dst)
            write_trial(d, dst, log, meta)
            held_written.append(100 + n)
            continue
        for r in range(1, args.own_repeat + 1):
            write_trial(d, out / f'trial_{100 * r + n}', log, meta)
        n_own += 1

    n_oth, oth_held, oth_idle, oth_back = 0, [], 0, 0
    if args.other:
        oheld = resolve(args.other_heldout_out)
        for n, d in trials_in(resolve(args.other)):
            if n in args.other_exclude or not (d / 'data_log.json').exists() or not (d / 'metadata.json').exists():
                continue
            log, n_idle, n_back = clean_own(json.load(open(d / 'data_log.json')))
            if not log:
                continue
            meta = json.load(open(d / 'metadata.json'))
            oth_idle += n_idle
            oth_back += n_back
            if n in args.other_holdout:
                dst = oheld / f'trial_{7000 + n}'
                if dst.exists():
                    shutil.rmtree(dst)
                write_trial(d, dst, log, meta)
                oth_held.append(7000 + n)
                continue
            for r in range(args.other_repeat):
                write_trial(d, out / f'trial_{7000 + 1000 * r + n}', log, meta)
            n_oth += 1
        print(f"+ {n_oth} other-team trials x{args.other_repeat} from {args.other} (dropped {oth_idle} mid-flight "
              f"idle + {oth_back} backward steps; excluded {args.other_exclude}); held out -> {oheld} {oth_held}")

    n_syn = 0
    for sdir in args.synthetic:
        for n, d in trials_in(resolve(sdir)):
            if (d / 'data_log.json').exists() and (d / 'metadata.json').exists():
                write_trial(d, out / d.name, json.load(open(d / 'data_log.json')), json.load(open(d / 'metadata.json')))
                n_syn += 1
    if args.synthetic:
        print(f"+ {n_syn} synthetic trials from {args.synthetic}")
    print(f"{out}: {n_staff} staff trials + {n_own} own trials x{args.own_repeat} "
          f"(own demos: dropped {dropped_idle} mid-flight idle + {dropped_back} backward steps)")
    if args.holdout:
        print(f"held out (not in training): own {args.holdout} -> {held} trials {held_written}")
        missing = [h for h in args.holdout if 100 + h not in held_written]
        if missing:
            print(f"Warning: held-out own trials {missing} not found or unusable")
    else:
        print("nothing held out (final-model folder)")


if __name__ == '__main__':
    main()
