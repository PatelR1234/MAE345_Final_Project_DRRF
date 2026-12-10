"""Guided full run-through: camera check -> dry run -> short test flight -> full course.

Run from the repo root:
    python ai_outputs/run_through.py --camera 0 --group 3

Each step waits for Enter (s = skip, q = quit). It only calls fly_policy.py with the
right arguments, so flying behaves exactly as when you run fly_policy.py yourself.
Keys during a flight: esc = EMERGENCY STOP (motors off), l or Ctrl-C = land. Run it from a Terminal with
Input Monitoring + Accessibility: under Claude Code the keys are ignored (the process isn't trusted).
"""
import argparse
import signal
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLY = ROOT / 'ai_outputs' / 'fly_policy.py'
CROP_TOP = 110   # rows the models cut off the top (receiver overlay); stats['crop_top'] in the checkpoints


def ask(title, lines):
    print('\n' + '=' * 70 + f'\n{title}\n' + '=' * 70)
    for line in lines:
        print('  ' + line)
    while True:
        r = input('\nEnter = go, s = skip, q = quit: ').strip().lower()
        if r in ('', 's', 'q'):
            if r == 'q':
                sys.exit('Stopped.')
            return r == ''


def run(cmd):
    """Run a child process; Ctrl-C goes to the child (fly_policy lands on it), not to us."""
    print('\n$ ' + ' '.join(str(c) for c in cmd) + '\n')
    old = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        code = subprocess.call([str(c) for c in cmd], cwd=ROOT)
    finally:
        signal.signal(signal.SIGINT, old)
    print(f'\n(finished, exit code {code})')
    return code


def camera_check(index):
    import cv2
    cap = cv2.VideoCapture(index)
    ok, frame = cap.read()
    if not ok:
        cap.release()
        print(f'No frame from camera {index}. Is the receiver plugged in, and is the notebook / another camera app closed (only one program can use it)? Try another --camera '
              f'(camera_test.ipynb Part 1 lists them).')
        return False
    h, w = frame.shape[:2]
    print(f'Camera {index}: {w}x{h}' + ('' if (w, h) == (640, 480) else '  <-- NOT 640x480, probably the wrong camera'))
    print('Window open. Static is normal until the receiver locks on: power the drone, hold it next to the\n'
          'receiver, hold the receiver\'s LEFT button a few seconds. Wave a hand in front of the drone camera\n'
          'to check the picture is yours. Everything above the red line is cut off before the model sees it\n'
          '(the overlay text should be above it). Press q in the window when done.')
    while ok:
        view = frame.copy()
        cv2.line(view, (0, CROP_TOP), (w, CROP_TOP), (0, 0, 255), 2)
        cv2.imshow('receiver (q to close)', view)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        ok, frame = cap.read()
    cap.release()
    cv2.destroyAllWindows()
    return True


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--camera', type=int, required=True, help='receiver index (camera_test.ipynb Part 1)')
    p.add_argument('--group', type=int, help='drone radio channel (same as keyboard_control_IL.py --group)')
    p.add_argument('--ckpt', default='models/mnv3_all.pt',
                   help='classify model: flew best on the real course (Dec 10); regress = models/mnv3_all_regress.pt')
    p.add_argument('--smooth', type=float, default=0.7)
    p.add_argument('--land-distance', type=float, default=2.7, help='metres forward before landing (2.7 = Dec 10 course; 3.09 hit the net)')
    p.add_argument('--test-time', type=float, default=15.0, help='policy time limit for the short test flight (s)')
    args = p.parse_args()

    fly = [sys.executable, FLY, '--ckpt', args.ckpt, '--camera', args.camera,
           '--smooth', args.smooth, '--land-distance', args.land_distance]

    if ask('STEP 1/4: camera check', ['Live view from the receiver with the crop line drawn.']):
        if not camera_check(args.camera):
            sys.exit('Fix the camera first.')

    if ask('STEP 2/4: dry run (no drone connection)',
           ['Prints the action the model picks at 20 Hz. Carry the drone through the course at ~0.5 m height.',
            'Expect: steer away from poles, forward when the path is clear. Ctrl-C to stop.',
            'Also check the per-frame time it prints stays well under 50 ms.']):
        run(fly + ['--dry-run'])

    if args.group is None:
        sys.exit('\nNo --group given, so stopping before the flights. Rerun with --group <radio channel>.')

    safety = ['SAFETY: battery charged, props OK, area clear, someone on the keyboard.',
              'Keys: esc = EMERGENCY STOP (motors off) | l or Ctrl-C = land.',
              'It connects, then asks for Enter again before taking off.']

    if ask(f'STEP 3/4: short test flight ({args.test_time:.0f} s limit)',
           ['First real run of the flight code: use open space or a single pole.'] + safety):
        run(fly + ['--group', args.group, '--record', '--max-time', args.test_time])

    while ask('STEP 4/4: full course (repeatable)',
              ['Start position, facing the course. Lands after '
               f'{args.land_distance} m forward or 40 s. Saved to flight_logs/.'] + safety):
        run(fly + ['--group', args.group, '--record'])
    print('\nDone. Flight logs are in flight_logs/ (send them over if anything looked wrong).')


if __name__ == '__main__':
    main()
