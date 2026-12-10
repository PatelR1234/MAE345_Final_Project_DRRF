# Trained policies

Trained 2026-12-08/09 on the 38 staff demos (`il_dataset/`), CPU, mobilenet_v3_small backbone.
Full comparison of every run: `RESULTS.md`. Reaction-delay analysis: `shift_analysis.txt`.

| file | what | use |
|---|---|---|
| `mnv3_all_regress.pt` | regression, all 38 trials, 9 epochs | **try first**: regression steered the same way as the pilot +2.8 pts more often than classification on every held-out split |
| `mnv3_all.pt` | classification, all 38 trials, 7 epochs | fallback, if regression steers too gently near poles |
| `mnv3.pt` | classification, 30 trials (8 held out), best epoch 6 | the one with honest held-out numbers (63.8% exact, 68.2% same side), for the slides |

The two `_all` models trained on every trial, so their val numbers are not held out.
About 20 ms per frame on a laptop CPU (budget 50 ms at 20 Hz).

## Flying (from the repo root)

Easiest: the guided run-through (camera check -> dry run -> short test flight -> full course; Enter / s = skip / q = quit at each step). Close camera_test.ipynb first, only one program can use the camera.
```
python ai_outputs/run_through.py --camera <receiver index> --group <radio channel>
```
Or run each step yourself:

`il_dataset/` isn't needed to fly, but without it pass `--land-distance 3.09`
(the demos' mean forward distance, which is otherwise read from the dataset):

    python ai_outputs/fly_policy.py --ckpt models/mnv3_all_regress.pt --dry-run --smooth 0.5 --land-distance 3.09
    python ai_outputs/fly_policy.py --ckpt models/mnv3_all.pt --dry-run --smooth 0.5 --land-distance 3.09

`--smooth` 0.5-0.7 was best in replay. Add `--camera <index>` for the receiver (check with
camera_test.ipynb Part 1). Drop `--dry-run` only after the dry run looks right; keep `esc` (motor cut) ready.
