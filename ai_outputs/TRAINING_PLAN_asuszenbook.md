# Overnight training plan: asuszenbook (ASUS Zenbook, i9 + RTX 4070, Windows, `cuda`)

For a person or a Claude session on **the Zenbook**. The Mac has its own plan, `TRAINING_PLAN_m3mac.md`; both
feed the same flight test. Written Dec 10 2026. **Round r10 (Dec 13 2026, below) is the current job; round r11 runs right after it.** The Dec 10
plan after it is history.

## Round r10 (Dec 13 2026): build on r3 with expert demos of the cases it fails

### Why
On Dec 13 the r3 pick (`models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt`) flew about 30 flights on ~16 layouts. It is
still the best model by far:
- r6, r7, r5 and `mnv3_combined` all failed where r3 failed, and r6 also failed on a layout r3 passed.
- Offline scores did not predict any of this.

At the new settings (`--land-distance 3.15 --max-time 35`) r3 lands in the box on almost every layout made of
separate poles or one cluster with a clear lane. That includes low light, an offset and tilted start, a V slot,
a slalom and 4 poles bunched in front of the box.

**It fails in 4 situations.** Every model we have fails in the same ones, so no recipe change will fix them. Only
new demos can:
1. **Two narrow gaps of about equal size** (layout H4): left/right tie, oscillates in place, sometimes hits a pole.
   Spreading the poles fixed it.
2. **Sloping walls of poles** (left- or right-sloping diagonal lines, H13/H14): it slides sideways along the wall
   into a pole, or stalls at 0.85-1.1 m.
3. **Hovering just in front of the box** (2.6-3.1 m): left/right dithering for 10-20 s before (or instead of) the
   last few cm.
4. **Pole hits on sideways moves**: the camera can't see beside the drone, so it slides into poles it has passed,
   or cuts back too early round a pole.

`flight_logs/FLIGHTS.md` has every flight with notes. All run folders are `run_20261213_*`.

### The new data: expert demos, own trials 44-71 (28 demos, recorded Dec 13 on the Mac)
- Flown on those situations: commit to one gap early, fly the full length of a wall, sidestep only while the
  pole in front is in view, keep going past a pole before cutting back, and go straight into the box.
- Zip: `MAE345_expert_demos_2026-12-13.zip` (Google Drive, `DATA.md`), 1.55 GB, 12,571 files.
  SHA-256 `b77a5b0d70d1a0d733d91952a861817f3da8666c798401851d52294af4cdf40c`. Unzip at the repo root, so
  `imitation_data\trial_44\images\...` exist next to `trial_02..43`. The logs and plots are also in git.
- Checked on the Mac:
  - Every step has its image, crop 110, height steady (z 0.49-0.58).
  - Mid-flight idle steps (up to 2 s; 42 in trial 53) and backward steps (59 in trial 46, 24 in trial 49,
    22 in trial 58) are dropped by the merge, as before.
- **Exclude trial 56**: its state was never logged (x = y = z = 0 throughout). The images and keys look fine, but
  the zero distance would skew `mean_forward_distance` and the state stats. Use `--exclude 56`.
- Hold out **52 and 65** to score the expert cases (`--expert-holdout`, written to `train_data\heldout_expert`).
  If the person who flew them says other trials show the tight-gap or wall cases better, use those instead.

### Recipes (all classify mnv3, crop 110, `--aug robust --label-smoothing 0.2 --no-hover-weight`)
`--no-hover-weight` is needed: r7 showed the hover bias grows with dataset size (r7: 37% hover predictions).
The Mac's 1-epoch test run (below) confirmed it: 0% hover predictions.

**How much weight the expert demos get.** One copy is 10.1k frames, about as many as all 37 earlier own demos
(11.3k); staff = 13.7k. Expert share of the training frames: ×1 = 29%, **×2 = 45%**, ×3 = 55%, ×5 = 67%.
- Past ~50% the old demos stop dominating, and r3's general flying is what we must keep.
- ×5 is dropped.
- ×2 is the main bet: the expert demos are full course flights by the same pilot, so they are good general data
  as well as the hard cases.

| run | start | data | lr / epochs | what it tests |
|---|---|---|---|---|
| `r10a_ftr3_exp2_e4` | **the r3 pick** (`--init models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt`) | staff + own ×1 + expert ×2 | 5e-5 / 4 | keep r3's flying, add the new cases (main bet) |
| `r10b_ftr3_exp3_e4` | the r3 pick | staff + own ×1 + expert ×3 | 5e-5 / 4 | more weight on the new cases |
| `r10c_ftall_exp2_e9` | `models/mnv3_all.pt` (r3's own recipe, lr 1e-4) | staff + own ×1 + expert ×2 | 1e-4 / 9 | r3's recipe re-run with the new data |

- **4 seeds each (0-3)** as held-out runs, with own 8 19 30 41 and expert 52 65 left out. r6 found that seed noise
  hides recipe differences under 4 seeds. Runs are short: ~1-1.5 min per epoch on the 4070 (~45k frames; the Mac took 182 s), so all 12 runs take about 1.5 h.
- Then the all-data version of the best recipe (seeds 20, 21; `--holdout` and `--expert-holdout` with no numbers).
- **Not** the other team's data, robust2 or consistency: r5-r7 found none of them helped in flight.
- Round r8 (the Zenbook's, `training_results/r8/`, third group's demos from another room) is separate and not flown;
  r10 leaves that data out, so any change in flight comes from the expert demos alone.

```
set PY=C:\Users\patel\miniconda3\envs\mae345\python.exe
%PY% ai_outputs\merge_demos.py --out train_data\exp2 --expert-from 44 --expert-repeat 2 --exclude 56 --expert-holdout 52 65
%PY% ai_outputs\merge_demos.py --out train_data\exp3 --expert-from 44 --expert-repeat 3 --exclude 56 --expert-holdout 52 65
set FT=--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --aug robust --label-smoothing 0.2 --no-hover-weight
for %s in (0 1 2 3) do (
  %PY% -u ai_outputs\train.py %FT% --init models\r3__ft_comb1_e9_rob_ls2_alldata_s21.pt --lr 5e-5 --epochs 4 --data train_data\exp2 --seed %s --name r10__ftr3_exp2_e4_s%s > training_results\r10\logs\ftr3_exp2_e4_s%s.log 2>&1
  %PY% -u ai_outputs\train.py %FT% --init models\r3__ft_comb1_e9_rob_ls2_alldata_s21.pt --lr 5e-5 --epochs 4 --data train_data\exp3 --seed %s --name r10__ftr3_exp3_e4_s%s > training_results\r10\logs\ftr3_exp3_e4_s%s.log 2>&1
  %PY% -u ai_outputs\train.py %FT% --init models\mnv3_all.pt --lr 1e-4 --epochs 9 --data train_data\exp2 --seed %s --name r10__ftall_exp2_e9_s%s > training_results\r10\logs\ftall_exp2_e9_s%s.log 2>&1
)
```
(`mkdir training_results\r10\logs` first. In a .bat file write `%%s` instead of `%s`.)
All-data folder for the final runs:
`merge_demos.py --out train_data\exp2_all --expert-from 44 --expert-repeat 2 --exclude 56 --holdout --expert-holdout`
(use the winning repeat). Building it doesn't touch `train_data\heldout_expert`.

### Already checked on the Mac (Dec 13 evening)
- `merge_demos.py` builds `exp3` and `exp3_all` correctly:
  - `exp3`: 38 staff + 37 own + 25 expert ×3 trials, with 152 and 165 written to `heldout_expert`.
  - `exp3_all`: 27 expert trials.
- A 1-epoch `r10a`-style run (×3, seed 0, MPS, 182 s) loaded the r3 pick, kept its action set and crop, and put
  weight 0 on hover.
- Benchmark, clean frames, flight settings, net correct turns:

| model | `heldout_expert` (52, 65) | `heldout` (own 8 19 30 41) |
|---|---|---|
| r3 pick | 40.9 (wrong-way 2.9) | SEEN (trained on them) |
| r6 alldata_s20 | 44.6 | SEEN |
| 1-epoch r10 test | **48.8** (wrong-way 0.0) | 68.0 (r7 table: r3 held-out run 59.0) |

  The expert cases improved after one epoch, with no sign of forgetting. The full 4-epoch, 4-seed runs decide.
  Note that r3 predicts hover on 10% of the expert frames (5% on ordinary ones): it hesitates exactly in these cases.
- The r3 pick and the r6 all-data models were trained on `heldout`, so compare against the held-out r3 runs
  (`r3__ft_comb1_e9_rob_ls2_s0`, `_s2`) there and on `heldout_other`.

### Score (rank by these, flights decide)
```
%PY% -W ignore ai_outputs\evaluate_policies.py checkpoints\r10__*.pt models\r3__ft_comb1_e9_rob_ls2_alldata_s21.pt ^
  models\r3__ft_comb1_e9_rob_ls2_s0.pt models\r3__ft_comb1_e9_rob_ls2_s2.pt ^
  --sets train_data\heldout train_data\heldout_other train_data\heldout_expert --out training_results\r10\benchmark
```
Rank recipes by their **mean over the 4 seeds**, not the best seed. Look at all perturbation conditions too
(lighting and colour are demo-day flights).
1. `heldout_expert`: net correct turns (flight settings) must beat the r3 pick's 40.9 clearly. That's the point
   of r10. Only 2 demos, so use it to find a recipe that clearly helps, not to separate close ones.
2. `heldout_other` wrong-way must not rise above the held-out r3 runs' (r6's finding: that set matched the
   flights).
3. `heldout`: net correct turns no more than ~2 points below the held-out r3 runs. A model that learns the new
   cases but loses what r3 does well is a step back.
4. Hover predictions stay near 0, and the turn-share columns show no collapse.

### Hand-off
- Copy the best held-out run and the 2 all-data runs of the winning recipe to `models/r10__*.pt`.
- Write `training_results/r10/SUMMARY.md` with the table, commit, push.
- The Mac flies them against r3:
  - First on the layouts r3 failed: tight 2-gap H4, the left- and right-sloping walls, a layout that made it hover
    at the box.
  - Then 3-4 layouts r3 passed, plus one low-light flight, to check nothing got worse.
  - Alternate r10 / r3 on each layout, as on Dec 13. Same start spot, battery >= 3.9 V.
- Fly command: `python ai_outputs/fly_policy.py --ckpt models/r10__<run>.pt --group 3 --camera 0 --smooth 0.7
  --land-distance 3.15 --max-time 35 --record`.

### Why this recipe (practice behind it)
- **Targeted data, not a new architecture.** Every model fails in the same places, so the error comes from what
  the data covers, not the recipe (Ross et al. 2011, DAgger). The expert demos add labels for the states the policy
  actually ends up in. If r10 still fails somewhere, the next step is the same again: put the drone where it
  failed, fly from there, and record the correction (HG-DAgger style).
- **Fine-tune the flight-tested model, replaying the old data** (rehearsal). Training on the new demos alone, or
  with them dominating, risks catastrophic forgetting of what r3 already flies well. That's why the low lr
  (5e-5), few epochs and ×2-×3 weight.
- **Rank by out-of-team and failure-case sets, over several seeds.** r6: our ordinary held-out demos couldn't
  tell r3 from r4, and one seed can mislead.
- **Flights decide.** Offline scores never predicted the Dec 12-13 flight ranking on their own.
- **A known limit: left/right ties.** Mirror augmentation stays on (the box is centred, so it's correct), but it
  makes any near-symmetric scene, like two equal gaps, a 50/50 label by construction. Demos that commit early
  shift the odds, but they can't remove an exact tie. If r10 still oscillates in front of equal gaps, the fix is
  in flight, not in training: a small hysteresis in `fly_policy.py` (keep the current side unless the other side
  wins by a margin). That's a Mac-side change; the earlier `--commit` rule blocked the other side outright and was
  tried only once.

## Round r11 (Dec 13 2026, after r10): the most robust policy: r8 + r3's strengths + expert demos + colour / low light

### Where we are (flights, `models/README.md`)
- **r8** (`r8__ft_comb1thr_e9_rob_ls2_s1`: r3's recipe + the third room's 11 trials) flew 8 / 10 into the box. It
  passed 2 layouts r3 failed (the right-sloping wall, a start that needed an early commit).
- **r3** flew 10 / 15 into the box at 3.15 m, plus 2 at 0.25 ft short. It fails on sloping walls.
- **Shared weaknesses:** oscillation over the box at 3.0-3.1 m, and hits on pure sideways moves. The expert
  demos (44-71) cover both, plus the tight gaps and walls.
- **Demo day needs low light and different-coloured (red / blue) poles.**
  - Low light: every model is level or better offline (`dark` within ±2 of clean), and r3 flew 2 low-light
    layouts cleanly.
  - **Colour is r8's weak spot**: on our held-out demos it loses 4-5 points of net correct turns under `hue` and
    `chswap` (58.8 -> 55.1 / 53.7), r3 only 1-3 (59.0 -> 58.1 / 56.9).

| model (held-out runs, own held-out, flight settings) | clean | dark | bright | hue | chswap |
|---|---|---|---|---|---|
| r8 ft_comb1thr s1 | 58.8 | 60.6 | 57.3 | 55.1 | 53.7 |
| r3 ft_comb1_e9 s0 | 59.0 | 59.6 | 59.0 | 58.1 | 56.9 |
| r6 ft_comb1_e15 s0 | 60.0 | 59.8 | 60.6 | 59.6 | 59.2 |

`chswap` = red <-> blue swap, exactly the "red poles become blue poles" case. Every run since r3 used
`--aug robust`, whose only colour change is a hue rotation on 35% of samples. The RGB channel permutation
(which includes red <-> blue) and grayscale of the default aug (`strong_photometric_aug`) were switched off.
`--aug both` brings them back on top of the robust aug.

### Recipes (all classify mnv3, crop 110, `--label-smoothing 0.2 --no-hover-weight`, 4 seeds each, held-out runs)
Data `exp2_thr` = staff + own ×1 + expert ×2 (exclude 56, hold out 52 65) + the third room's 11 training trials.
Build it the way r8 built `comb1_thr`, adding `--expert-from 44 --expert-repeat 2 --exclude 56 --expert-holdout 52 65`.
**No other-team data**: with it, every round got the hover bug and flew worse.

| run | start | aug | lr / epochs | what it tests |
|---|---|---|---|---|
| `r11a_ftr8_exp2thr_both_e4` | **the r8 pick** | `both` | 5e-5 / 4 | **main bet**: keep r8, add expert cases + red/blue robustness |
| `r11b_ftr8_exp2thr_rob_e4` | the r8 pick | `robust` | 5e-5 / 4 | same without the colour aug: isolates what `both` adds |
| `r11c_ftr3_exp2thr_both_e4` | the r3 pick | `both` | 5e-5 / 4 | r3 as the base instead (r3 holds colour better) |
| `r11d_ftall_exp2thr_both_e12` | `models/mnv3_all.pt` | `both` | 1e-4 / 12 | one clean model on all the data: r3/r8's recipe, between r3's 9 and r6's 15 epochs |

If r10's benchmark shows expert ×3 clearly beats ×2, use ×3 here.

### Score: robustness gates (`evaluate_policies.py`, all conditions, mean over the 4 seeds)
Sets: `heldout`, `heldout_other`, `heldout_third`, `heldout_expert`. Compare with the held-out r3 runs
(`r3__..._s0`, `_s2`), `r8__ft_comb1thr_e9_rob_ls2_s0/_s1` and the best r10 runs. A recipe passes only if:
1. **Expert cases:** `heldout_expert` net correct turns clearly above r3's 40.9.
2. **Colour:** on `heldout` and `heldout_other`, `hue` and `chswap` are no more than 2 points below clean. That's
   the red / blue gate: r8 fails it today (−4 / −5), r6 passes.
3. **Low light:** `dark` no more than 2 points below clean on every set.
4. **No step back:** `heldout`, `heldout_other` and `heldout_third` clean net within ~2 points of the best of r3 / r8;
   hover predictions ~0; no COLLAPSE flag.
Then the all-data versions (seeds 20, 21) of the 1-2 recipes that pass. Copy to `models/r11__*.pt`, write
`training_results/r11/SUMMARY.md`, commit, push.

### Flight test on the Mac (decides)
Alternate the r11 pick with r8 and r3 on the same layouts, battery >= 3.9 V, Mac plugged in:
1. The layouts r3 failed: tight 2-gap, both sloping walls.
2. **Demo-day conditions:** 2 flights in low light, 2 with **red and blue poles** swapped in (or red poles
   replaced by blue), on layouts r3 / r8 already passed. Then a lighting change mid-session.
3. 3-4 ordinary layouts, to check nothing got worse.

### Task for the Zenbook: build two `fly_policy.py` options (no retraining; OFF by default)
Both r3 and r8 still oscillate left/right over the box at 3.0-3.1 m (up to 16 s, sometimes landing 1 ft off
centre), and some flights flip-flop in front of two equal gaps (mirror augmentation makes symmetric scenes a 50/50
label by construction). These two options would help any model. Build them, with defaults that leave flying exactly
as it is today; the Mac flight-tests them.

1. **`--stall-land X`** (metres, default off; suggested value 2.8): when forward travel `x >= X` and x has grown
   by less than `--stall-dx` (default 0.05 m) over the last `--stall-time` seconds (default 3), stop the policy and
   land where it is. Stop reason `"stalled near the box at x.xx m"` in the metadata, like the other stop reasons.
   Put it in the main loop next to the `--land-distance` / `--max-time` checks (~line 344). Use the same
   travelled-distance variable as `--land-distance`, not raw `x`, so an offset or tilted start behaves the same.
2. **`--hysteresis M`** (default 0 = off; try 0.1-0.15): in `PolicyRunner`, after the EMA and mask, if the drone is
   currently moving to one side (the last command had vy != 0) and the argmax picks an action on the *other* side,
   keep the best action on the current side (or straight forward, whichever has the higher probability) unless
   the other side's probability beats it by more than M. Forward and same-side choices are never blocked, so
   it can't trap the drone the way the old `--commit` rule could (that rule blocked the other side outright for S s).
   Leave `--commit` in place.
- Save both values in the run metadata (`settings`), and in `flight_summary.py`'s table if there's a settings
  column.
- **Test offline before pushing** (the Zenbook can't fly):
  - **stall:** replay the logged positions of the Dec 13 flights that hovered at the box (`data_log.json` is in git:
    `run_20261213_180351` 16 s at 3.03-3.12 m, `run_20261213_175713`, `run_20261213_170451`, `run_20261213_161949`).
    Report when `--stall-land 2.8` would have landed each one, and where (x, y). It must **not** trigger on
    clean flights such as `run_20261213_175340` and `run_20261213_173341`.
  - **hysteresis:** run `PolicyRunner` on held-out demo frames (`train_data\heldout`, `heldout_expert`), and via
    `hil_dry_run.py --source` if flight frames are there, with M = 0 / 0.1 / 0.15. Report left<->right flips per
    100 steps, and agreement with the pilot (turn_same / wrong_way). Hysteresis should cut flips sharply and keep
    same-way turns within ~1-2 points. If agreement drops more, lower M.
- Mac flight test: the same model with and without each option, alternating, on a layout that made it hover at the
  box, and on the tight 2-gap layout.
  Fly command with both: `... --land-distance 3.15 --max-time 50 --stall-land 2.8 --hysteresis 0.1 --record`.
- Update `ai_outputs/README.md` and `CLAUDE.md` (the `fly_policy.py` bullet), commit, push.

## What this machine tests
Both laptops train **classification, `mobilenet_v3_small`, crop 110** (the setup of `models/mnv3_all.pt`, the model
that flies today). This machine tests **training from ImageNet on staff + own demos**: how much weight our own
course should get, and whether longer training helps.

| recipe | data | epochs | start |
|---|---|---|---|
| `scratch_comb1_e7` | 38 staff + own demos | 7 | ImageNet, lr 3e-4 (mnv3_all's recipe) |
| `scratch_comb3_e7` | 38 staff + own demos ×3 | 7 | ImageNet |
| `scratch_comb5_e7` | 38 staff + own demos ×5 | 7 | ImageNet |
| `ft_comb3_e3` | 38 staff + own demos ×3 | 3 | fine-tune `mnv3_all.pt`, lr 1e-4 (overlaps the Mac, as a cross-check) |
| `scratch_comb<best>_e12` | the best of ×1 / ×3 / ×5 | 12 | ImageNet (added automatically after the others) |

- Own demos are oversampled ×3 / ×5, so the model sees this course's goal box more.
- **Phase 1** (up to 5 h): each recipe with seeds 0, 1, 2 (the 12-epoch recipe gets 2 seeds), scored on held-out
  own demos 8, 19, 30, 41.
- **Phase 2** (until 7.5 h): more seeds of the best recipe, plus the runner-up every third run.
- **At the end:** the 3 best checkpoints are copied to `models/asuszenbook__<run>.pt`.

The Mac measured 64 s per epoch on staff + own demos. The 4070 should be about as fast or faster, so a 7-epoch run
takes under 10 min on ×1 and about 25 min on ×5. The queue only starts a run if it will finish in time.

Scoring (`score_heldout.py`, flight code path, `--smooth 0.7`): `steer_final` = on the final straight, when the
pilot steered toward the box, how often the model did too. `score = (side + steer_final) / 2`.
For comparison, `mnv3_all.pt` scores 46.4 (steer_final 31.5).

## Setup (once, about 30 min, mostly downloads)
1. Clone or pull the repo: `git clone https://github.com/PatelR1234/MAE345_Final_Project_DRRF.git`
   (or `git pull`). **Keep the path short and on one drive** (e.g. `C:\MAE345\...`, not deep inside OneDrive).
   OneDrive "files on demand" can make images unreadable offline, so turn it off for this folder or use a
   folder outside OneDrive.
2. Get the data into the repo root (see `DATA.md`):
   - Staff demos: `il_dataset.zip` (README link) → unzip so that `il_dataset\trial_01 ... trial_38` sit directly
     in the repo. Watch for `il_dataset\il_dataset\` nesting.
   - Own demos: `MAE345_own_demos.zip` (Google Drive, `DATA.md`) → unzip at the repo root so that
     `imitation_data\trial_02\images\...` exist. Delete `imitation_data\trial_01` and `trial_22` (incomplete;
     the merge skips them anyway).
3. Python env (Anaconda Prompt):
   ```
   conda env create -f env-mae345.yml        # skip if mae345 exists
   conda activate mae345
   pip install --force-reinstall torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121
   python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
   ```
   This must print `True NVIDIA GeForce RTX 4070 Laptop GPU`. If it prints `False`, update the NVIDIA driver and
   redo the pip line; don't train on the CPU.
4. Check the data: `python dataloader.py` (must end with "DataLoader test passed").
   Then `python ai_outputs/training_queue.py --machine asuszenbook --dry-run`.

## Keep it running all night (Windows)
- **Plug in the charger.** Use the **Best performance** power mode (Settings → System → Power & battery). In
  MyASUS, choose **Performance / Full speed** fan mode, not Whisper or Silent, which throttle the GPU.
- Settings → System → Power & battery → Screen and sleep: **"When plugged in, put my device to sleep after":
  Never**. Turning the screen off is fine.
- Control Panel → Power Options → Choose what closing the lid does → **"When plugged in: Do nothing"**, or keep
  the lid open.
- Windows Update → **Pause updates for 1 week**, so it doesn't restart overnight.
- Keep it on a hard surface with the vents clear.
- Run in **Anaconda Prompt** (not a VS Code terminal that might be closed), and don't close that window.

## Start it
```
cd C:\path\to\MAE345_Final_Project_DRRF
conda activate mae345
python ai_outputs\training_queue.py --machine asuszenbook --hours 7.5
```
- **If DataLoader worker errors appear** (Windows multiprocessing): add `--num-workers 0`, which is slower but safe.
- **Check progress:** `training_results\asuszenbook\queue.log` and `SUMMARY.md` (updated after every run).
  `nvidia-smi` should show python using the GPU.
- **If it stops:** run the same command again with the hours left, e.g. `--hours 3 --phase1-hours 1`.
  Finished runs are skipped.

## When it's done (morning)
1. Read `training_results\asuszenbook\SUMMARY.md`.
2. Bring `models\asuszenbook__*.pt` (3 files, a few MB each) and `training_results\asuszenbook\` to the Mac, which
   flies the drone. Either way works:
   - `git add models\asuszenbook__*.pt training_results\asuszenbook` → commit → `git pull --rebase` → push.
     Don't commit `train_data\`, `checkpoints\` or the data folders; `.gitignore` covers them.
   - Or copy them by USB / Google Drive into the Mac's repo, same paths.
3. On the Mac, follow "When it's done" and "Tomorrow" in `TRAINING_PLAN_m3mac.md`: one comparison table, then
   fly the top 2–3, with `models/mnv3_all.pt` as the fallback.

## Files
`ai_outputs/merge_demos.py` (builds `train_data\`), `ai_outputs/train.py` (`--init` = fine-tune),
`ai_outputs/score_heldout.py`, `ai_outputs/training_queue.py`.

## Mac results (for comparison, Dec 11)
See `training_results/m3mac/SUMMARY.md`. Best fair held-out score among eligible Mac runs: 73.2 (`ft_comb1_e6`).
Also check the Zenbook's models on the real flights, on the Mac (it has the flight frames):
`python ai_outputs/replay_flights.py models/asuszenbook__*.pt` (Mac models: 85-94% toward the box; mnv3_all 9.5%).
