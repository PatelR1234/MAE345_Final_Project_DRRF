"""Merge the staff demos and our own demos into one training folder, without copying any images.

    python ai_outputs/build_combined.py --out C:/Users/<you>/mae345_combined

Each output trial folder holds only data_log.json + metadata.json; their image_path entries are
absolute paths to the original frames (the dataloader joins trial_dir / image_path, and joining
an absolute path keeps it), so the folder is a few MB and can live outside OneDrive.

Numbering: staff trial_01..38 keep their numbers; own trial_N -> trial_{100+N} (own demos are
numbered from 2 and would clash otherwise). --dup K adds K extra copies of every own demo as
trial_{100*(k+1)+N} (oversampling; exclude the copies of held-out trials when training).

Own demos only (as in CLAUDE.md's demo review): drop mid-flight steps with no key pressed (hover is
masked in flight; leading/trailing idle is trimmed by the dataloader anyway) and any step whose
action is not in the staff action set (backward key, etc.).
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAFF_ACTIONS = {(0.0, -0.2, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.2, 0.0, 0.0),
                 (0.2, -0.2, 0.0, 0.0), (0.2, 0.0, 0.0, 0.0), (0.2, 0.2, 0.0, 0.0)}


def key(a):
    return tuple(round(float(v), 3) + 0.0 for v in a)


def write(src, dst, log, note):
    dst.mkdir(parents=True, exist_ok=True)
    for e in log:
        e['image_path'] = str((src / e['image_path']).resolve())
    json.dump(log, open(dst / 'data_log.json', 'w'))
    meta = json.load(open(src / 'metadata.json'))
    meta['combined_from'] = str(src)
    meta['combined_note'] = note
    meta['total_timesteps'] = len(log)
    json.dump(meta, open(dst / 'metadata.json', 'w'), indent=1)


def clean_own(log):
    moving = [i for i, e in enumerate(log) if any(v != 0 for v in e['action'])]
    first, last = moving[0], moving[-1]
    keep, dropped_idle, dropped_other = [], 0, 0
    for i, e in enumerate(log):
        k = key(e['action'])
        if k not in STAFF_ACTIONS:
            dropped_other += 1
        elif first < i < last and k == (0.0, 0.0, 0.0, 0.0):
            dropped_idle += 1
        else:
            keep.append(e)
    return keep, dropped_idle, dropped_other


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--staff', default=str(ROOT / 'il_dataset'))
    p.add_argument('--own', default=str(ROOT / 'imitation_data'))
    p.add_argument('--out', required=True)
    p.add_argument('--no-staff', action='store_true', help='own demos only')
    p.add_argument('--dup', type=int, default=0, help='extra copies of every own demo')
    args = p.parse_args()
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f'{out} is not empty')

    n_staff = 0
    if not args.no_staff:
        for d in sorted(Path(args.staff).glob('trial_*')):
            if (d / 'data_log.json').exists():
                write(d, out / d.name, json.load(open(d / 'data_log.json')), 'staff demo, unchanged')
                n_staff += 1
    n_own, tot_idle, tot_other = 0, 0, 0
    for d in sorted(Path(args.own).glob('trial_*')):
        if not ((d / 'data_log.json').exists() and (d / 'metadata.json').exists() and (d / 'images').exists()):
            print(f'skip {d.name} (incomplete)')
            continue
        n = int(d.name.split('_')[1])
        log, idle, other = clean_own(json.load(open(d / 'data_log.json')))
        tot_idle += idle
        tot_other += other
        for k in range(args.dup + 1):
            note = f'own demo {d.name}, dropped {idle} mid-flight idle + {other} non-staff-action steps'
            write(d, out / f'trial_{100 * (k + 1) + n}', [dict(e) for e in log], note + (f', copy {k}' if k else ''))
        n_own += 1
    print(f'{out}: {n_staff} staff + {n_own} own demos (x{args.dup + 1}); own steps dropped: '
          f'{tot_idle} mid-flight idle, {tot_other} non-staff actions')


if __name__ == '__main__':
    main()
