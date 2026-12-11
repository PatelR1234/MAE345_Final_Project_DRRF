# Overnight training plan: asuszenbook (ASUS Zenbook, i9 + RTX 4070, Windows, `cuda`)

For a person or a Claude session on **the Zenbook**. The Mac has its own plan, `TRAINING_PLAN_m3mac.md`; both
feed the same flight test. Written Dec 10 2026.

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
