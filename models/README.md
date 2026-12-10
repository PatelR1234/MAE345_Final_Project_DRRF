# Trained policies

Trained 2026-12-08/09 on the 38 staff demos (`il_dataset/`), CPU, mobilenet_v3_small backbone.
Full comparison of every run: `RESULTS.md`. Reaction-delay analysis: `shift_analysis.txt`.

| file | what | use |
|---|---|---|
| `mnv3_all_regress.pt` | regression, all 38 trials, 9 epochs | better offline (+2.8 pts same steering side), but **flew worse** on the real course (Dec 10): steered too gently, missed poles |
| `mnv3_all.pt` | classification, all 38 trials, 7 epochs | **fly this one** (`--smooth 0.7`): dodged every pole on the real course (`flight_logs/FLIGHTS.md`) |
| `mnv3.pt` | classification, 30 trials (8 held out), best epoch 6 | the one with honest held-out numbers (63.8% exact, 68.2% same side), for the slides |

The two `_all` models trained on every trial, so their val numbers are not held out.
About 20 ms per frame on a laptop CPU (budget 50 ms at 20 Hz).

## Flying (from the repo root)

Easiest: the guided run-through (camera check -> dry run -> short test flight -> full course; Enter / s = skip / q = quit at each step). Close camera_test.ipynb first, only one program can use the camera.
```
python ai_outputs/run_through.py --camera <receiver index> --group <radio channel>
```
Or run each step yourself:

`il_dataset/` isn't needed to fly; pass `--land-distance` (otherwise read from the dataset as the staff demos'
mean, 3.09 m, which hit the net on our shorter Dec 10 course). The command used on Dec 10 (radio group 3, receiver = camera 0):

    python ai_outputs/fly_policy.py --ckpt models/mnv3_all.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record

Add `--dry-run` (and drop `--group`) to test without the drone. Run from a Terminal with Input Monitoring +
Accessibility, or `esc` (motor cut) and `l` (land) don't work. Real-flight results and lessons: `flight_logs/FLIGHTS.md`, `CLAUDE.md`.
