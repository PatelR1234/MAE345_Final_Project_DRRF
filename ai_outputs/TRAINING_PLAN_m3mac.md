# Overnight training plan: m3mac (this MacBook Pro, M3 Pro, `mps`)

For a person or a Claude session on **this Mac**. The other laptop has its own plan, `TRAINING_PLAN_asuszenbook.md`;
both feed the same flight test (see "Tomorrow" below). Written Dec 10 2026.

## What this machine tests
Both laptops train **classification, `mobilenet_v3_small`, crop 110** (the setup of `models/mnv3_all.pt`, the model
that flies today). They differ in *how* the new demos are used. This Mac tests **fine-tuning `mnv3_all.pt`**, i.e.
starting from the model that already dodges poles and teaching it this course's goal box:

| recipe | data | epochs | start |
|---|---|---|---|
| `ft_own_e2`, `ft_own_e4`, `ft_own_e8` | own demos only | 2 / 4 / 8 | `mnv3_all.pt`, lr 1e-4 |
| `ft_comb1_e3`, `ft_comb1_e6` | 38 staff + own demos | 3 / 6 | `mnv3_all.pt`, lr 1e-4 |
| `ft_comb3_e3` | 38 staff + own demos ×3 | 3 | `mnv3_all.pt`, lr 1e-4 |
| `scratch_comb1_e7` | 38 staff + own demos | 7 | ImageNet (= mnv3_all's own recipe; overlaps the Zenbook, as a cross-machine check) |

- **Phase 1** (about 2 h): each recipe with seeds 0, 1, 2, scored on held-out own demos 8, 19, 30, 41.
- **Phase 2** (until 7.5 h): more seeds of the best recipe, plus the runner-up every third run. A recipe is
  not eligible if it loses more than 3 points of pole-section steering against `mnv3_all.pt`.
- **At the end:** the 3 best checkpoints are copied to `models/m3mac__<run>.pt`.

Measured here: 64 s per epoch on staff + own demos and 46 s per epoch on own demos only; scoring takes about
20 s per checkpoint.

## Scoring
Every checkpoint is replayed through the flight code path (`score_heldout.py`: same mask, `--smooth 0.7`) on the 4
held-out demos. `steer_final` = on the final straight (from 1.6 m), when the pilot steered toward the box, how
often the model steered the same way. Today's misses were exactly there. `score = (side + steer_final) / 2`.

Before training, the baseline and two smoke tests scored as follows:

| model | side | poles | steer_final | score |
|---|---|---|---|---|
| `mnv3_all.pt` (flies today) | 61.3 | 70.0 | 31.5 | 46.4 |
| `mnv3_all_regress.pt` | 60.4 | 69.9 | 9.9 | 35.1 |
| smoke test: fine-tune on own demos, 1 epoch | 70.5 | 68.7 | 76.0 | 73.2 |
| smoke test: from scratch, staff + own, 1 epoch | 68.4 | 66.8 | 71.2 | 69.8 |

The held-out demos were recorded in the same session as the training demos, so they flatter every new model.
Use them to rank the new models against each other; only flights decide.

## Before you start (about 10 min)
1. Data: `il_dataset/trial_01..38` and `imitation_data/trial_02..43` (with `images/`) must be at the repo root.
   Both are already on this Mac. Elsewhere, see `DATA.md`.
2. `git pull`, then a dry run (prints every command; trains nothing):
   ```
   conda activate mae345
   python ai_outputs/training_queue.py --machine m3mac --dry-run
   ```
3. **Keep the Mac awake all night:**
   - **Plug in the charger.** Turn off Low Power Mode (System Settings → Battery).
   - **Keep the lid open.** Closing it sleeps the Mac even with `caffeinate`, unless an external display is attached.
     Dimming the screen is fine; the display may turn off.
   - System Settings → Battery → Options: turn on **"Prevent automatic sleeping on power adapter when the
     display is off"**.
   - System Settings → General → Software Update → Automatic updates: **turn off "Install macOS updates"** for
     tonight, so the Mac doesn't restart in the middle of training.
   - Start the queue under `caffeinate -dimsu` (below). It blocks idle sleep, display sleep and disk sleep for as
     long as the command runs. Optional, needs a password: `sudo pmset -c sleep 0`; undo tomorrow with
     `sudo pmset -c sleep 1`.
   - Run it in **Terminal**, not inside a Claude session or a VS Code terminal that might be closed. Don't quit
     Terminal; closing the window kills the queue. Quit other heavy apps (Chrome, Zoom). Make sure about 2 GB of
     disk is free.

## Start it
```
cd "<repo root>"
conda activate mae345
mkdir -p training_results
caffeinate -dimsu python ai_outputs/training_queue.py --machine m3mac --hours 7.5 2>&1 | tee -a training_results/m3mac_console.txt
```

- **Check progress** from another Terminal tab: `tail -f training_results/m3mac/queue.log`. The ranking so far
  is in `training_results/m3mac/SUMMARY.md`, updated after each run.
- **If it stops** (crash, reboot): run the same command again with the hours that are left, e.g.
  `--hours 3 --phase1-hours 1`. Finished runs are skipped.
- **One run failed?** The queue logs it and continues. See `training_results/m3mac/logs/<run>.log`.

## When it's done (morning)
1. Read `training_results/m3mac/SUMMARY.md`: recipes ranked and the best runs.
2. `models/m3mac__*.pt` = the 3 best. Check that each runs fast enough on this Mac:
   `python ai_outputs/fly_policy.py --ckpt models/m3mac__<run>.pt --camera 0 --dry-run` (the per-frame time must
   stay well under 50 ms).
3. Copy the Zenbook's `models/asuszenbook__*.pt` and `training_results/asuszenbook/` here (git pull if it pushed,
   or USB). Compare everything in one table:
   `python ai_outputs/score_heldout.py models/mnv3_all.pt models/m3mac__*.pt models/asuszenbook__*.pt`
4. Commit `models/*.pt` (the chosen ones, a few MB each) and `training_results/` (results only; checkpoints
   stay in `checkpoints/`, not in git). Push.

## Tomorrow: flight test
- Pick the top 2–3 by score, from either machine, mixing recipes (e.g. the best fine-tune + the best from-scratch),
  not 3 seeds of the same thing.
- Fly each twice from the usual start spot, with the usual command and only `--ckpt` changed:
  `python ai_outputs/fly_policy.py --ckpt models/<pick>.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record`
- After each flight: `python ai_outputs/flight_summary.py --last --result goal|miss --miss "<where>"`.
- Fly the one that lands in the box most. **`models/mnv3_all.pt` stays the fallback.**
- Fresh battery (≥ 3.9 V) and the drone's center on turf, not on the tape.

## Files
`ai_outputs/merge_demos.py` (builds `train_data/`: staff + own demos, renumbered, cleaned, held-out set),
`ai_outputs/train.py --init` (fine-tune), `ai_outputs/score_heldout.py`, `ai_outputs/training_queue.py`.
`train_data/` holds only logs that point to the images, so it is cheap to rebuild and is not in git.
