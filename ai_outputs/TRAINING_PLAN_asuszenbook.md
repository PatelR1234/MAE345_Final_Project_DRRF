# Overnight training plan: asuszenbook (ASUS Zenbook, i9 + RTX 4070, Windows, `cuda`)

For a person or a Claude session on **the Zenbook**. The Mac has its own plan, `TRAINING_PLAN_m3mac.md`; both
feed the same flight test. Written Dec 10 2026. **Round r10 (Dec 13 2026, below) is the current job.** The Dec 10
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

| run | start | data | lr / epochs | what it tests |
|---|---|---|---|---|
| `r10a_ftr3_exp3_e4` | **the r3 pick** (`--init models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt`) | staff + own ×1 + expert ×3 | 5e-5 / 4 | keep r3's flying, add the new cases (main bet) |
| `r10b_ftr3_exp5_e4` | the r3 pick | staff + own ×1 + expert ×5 | 5e-5 / 4 | more weight on the new cases |
| `r10c_ftall_exp3_e9` | `models/mnv3_all.pt` (r3's own recipe, lr 1e-4) | staff + own ×1 + expert ×3 | 1e-4 / 9 | r3's recipe re-run with the new data |

- 2 seeds each (0, 1) as held-out runs (own 8 19 30 41 + expert 52 65 left out).
- Then the all-data version of the best recipe (seeds 20, 21; `--holdout` and `--expert-holdout` with no numbers).
- **Not** the other team's data, robust2 or consistency: r5-r7 found none of them helped in flight.
- Round r8 (the Zenbook's, `training_results/r8/`, third group's demos from another room) is separate and not flown;
  r10 leaves that data out, so any change in flight comes from the expert demos alone.

```
set PY=C:\Users\patel\miniconda3\envs\mae345\python.exe
%PY% ai_outputs\merge_demos.py --out train_data\exp3 --expert-from 44 --expert-repeat 3 --exclude 56 --expert-holdout 52 65
%PY% ai_outputs\merge_demos.py --out train_data\exp5 --expert-from 44 --expert-repeat 5 --exclude 56 --expert-holdout 52 65
set FT=--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --aug robust --label-smoothing 0.2 --no-hover-weight
%PY% -u ai_outputs\train.py %FT% --init models\r3__ft_comb1_e9_rob_ls2_alldata_s21.pt --lr 5e-5 --epochs 4 --data train_data\exp3 --seed 0 --name r10__ftr3_exp3_e4_s0
%PY% -u ai_outputs\train.py %FT% --init models\r3__ft_comb1_e9_rob_ls2_alldata_s21.pt --lr 5e-5 --epochs 4 --data train_data\exp5 --seed 0 --name r10__ftr3_exp5_e4_s0
%PY% -u ai_outputs\train.py %FT% --init models\mnv3_all.pt --lr 1e-4 --epochs 9 --data train_data\exp3 --seed 0 --name r10__ftall_exp3_e9_s0
```
Repeat with `--seed 1`, writing logs to `training_results\r10\logs\`. For the all-data folder:
`merge_demos.py --out train_data\exp3_all --expert-from 44 --expert-repeat 3 --exclude 56 --holdout --expert-holdout`.

### Score (rank by these, flights decide)
```
%PY% -W ignore ai_outputs\evaluate_policies.py checkpoints\r10__*.pt models\r3__ft_comb1_e9_rob_ls2_alldata_s21.pt models\r3__ft_comb1_e9_rob_ls2_s0.pt ^
  --sets train_data\heldout train_data\heldout_other train_data\heldout_expert --out training_results\r10\benchmark
```
- `heldout_expert` (trials 152, 165): **net correct turns must beat r3's clearly.** That's the point of r10.
- `heldout_other` wrong-way must not rise above r3's (r6's finding: that set matched the flights). Same for
  `heldout`: no more than ~2 points below r3. A model that learns the new cases but loses what r3 does well is a
  step back.
- Check the hover share in the report (r3 ~5%). It should stay low with `--no-hover-weight`.

### Hand-off
- Copy the best held-out run and the 2 all-data runs to `models/r10__*.pt`.
- Write `training_results/r10/SUMMARY.md` with the table, commit, push.
- The Mac flies them against r3 on the layouts r3 failed: tight 2-gap H4, the left and right sloping walls.
  Then 3-4 of the layouts it passed, to check nothing got worse.
- Fly command: `python ai_outputs/fly_policy.py --ckpt models/r10__<run>.pt --group 3 --camera 0 --smooth 0.7
  --land-distance 3.15 --max-time 35 --record`.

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
