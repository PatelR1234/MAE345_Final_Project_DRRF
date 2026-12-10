# MAE345 Final Project: vision-based obstacle avoidance with imitation learning

Behavior cloning for a Crazyflie 2.1 Brushless with an analog FPV camera (Skydroid
5.8G receiver, seen as a 640x480 webcam). The policy flies from the start position to the goal region
through a pole course using only the camera. Course instructions: `README.md` (the course's own;
its paths say `F2026/FinalProject/`, but here everything lives at this repo's root).

## Environment
- **macOS** (zsh, VS Code). The README's macOS notes apply: the app running Python needs
  Camera and Input Monitoring (+ Accessibility) permission, or the receiver / pynput won't work.
- This folder is its own git repo (remote: `PatelR1234/MAE345_Final_Project_DRRF` on GitHub).
  The course repo is cloned next to it at `../F2026` (labs 1-8; no `FinalProject/` folder there).
  Course files were copied in individually.
- Python envs (anaconda at `/opt/anaconda3`):
  - `mae345` (python 3.9, from `env-mae345.yml`): has torch 2.5.1, torchvision 0.20.1, numpy 1.26,
    cflib 0.1.27, so it can run everything (the README's separate `mae345-il` env isn't needed here).
    **Missing pynput** (`pip install pynput`), which keyboard_control_IL.py and fly_policy.py need.
  - `drone/`: a python 3.13 venv with cfclient + cflib (for cfclient / firmware flashing). Self-ignored,
    not tracked. It was created at `../F2026/drone` and moved, so its `bin/` scripts may point at
    the old path; recreate it if they break.
- Camera index: receiver is usually not 0 on a Mac with a built-in camera, and macOS can renumber
  cameras on replug. Check with notebook Part 1; `keyboard_control_IL.py` refuses non-640x480 cameras.
- `il_dataset/` (38 staff demos, 1.2 GB, crop 110) is only needed to train or replay, not to fly (link in README).
  It must contain `trial_01 ... trial_38` directly (watch for `il_dataset/il_dataset/` nesting).
- `.gitignore` ignores `il_dataset/`, `checkpoints/`, `eval_videos/`, `flight_logs/`, `runs/` (not `imitation_data/`, not `models/`).

## Files
Course-provided (don't change their data format):
- `keyboard_control_IL.py`: fly with keyboard, record (image, state, action) at 20 Hz into `imitation_data/trial_XX/`.
  Args: `--group` (radio channel, URI `radio://0/<group>/2M`), `--camera`, `--crop` (default 80), `--rate`, `--out`, `--no-analysis`.
- `analyze_il_data.py`: per-demo checks, plots, `trajectory.mp4`.
- `dataloader.py`: `create_dataloaders`, `CrazyflieILDataset`, `preprocess_frame`, `mean_forward_distance`,
  `recorded_crops`, `split_trials`. Image size 144x256, ImageNet normalization. Crops every demo to the
  largest crop (staff = 110), trims idle frames, mirror augmentation with label flipping (vy, yaw_rate),
  trial-level train/val split, `get_stats()` to save with the model. `python dataloader.py` = self-check.
- `camera_test.ipynb`: camera / receiver setup.
- `crazyflie-tips.md`, `photos/`, `env-mae345.yml`, `firmware-precompiled/` (cf2 / cf21bl .bin),
  `LICENSE`: course reference material.
- `quad_utils/`, `quad_data/`: quadrotor model, plotting, LQR gains from earlier labs. Not used by the
  final-project pipeline.

AI-written (with Claude), in **`ai_outputs/`**. The top-level pipeline below has been trained and replayed on
the real demos (`models/`, `models/RESULTS.md`), not yet flown. Keep new AI-written
code in this folder. Each file puts the repo root on `sys.path` (`ROOT = Path(__file__).resolve().parent.parent`)
to import `dataloader`, and defaults its data/output paths to `ROOT/il_dataset`, `ROOT/checkpoints`,
`ROOT/eval_videos`, `ROOT/flight_logs`. Run from the repo root as `python ai_outputs/train.py ...`.
`ai_outputs/README.md` = usage.
- `ai_outputs/policy_model.py`: backbone (`resnet18` pretrained default, `mobilenet_v3_small`, `small_cnn`) ->
  **SpatialPool** (1x1 conv -> 3x4 adaptive avg pool -> flatten) -> MLP head. Optional state input via `config['state_keys']`.
- `ai_outputs/train.py`: classification over the action set (default; label smoothing 0.1, sqrt class weights) or
  `--mode regress`. AdamW, backbone LR x0.3, cosine schedule. Extra training-only photometric aug
  (gamma/brightness/white balance, RGB permutation, grayscale, noise) for the lighting-change and
  recolored-obstacle flights. Saves best val balanced accuracy to `checkpoints/<name>.pt` =
  {model, stats, config, epoch, val, args} + `<name>_history.json`.
- `ai_outputs/evaluate.py`: offline replay of val trials through the raw-frame path; accuracy, same-steering-side rate,
  `--video` overlays (green pilot, red policy) in `eval_videos/`.
- `ai_outputs/fly_policy.py`: PID + estimator wait, arm, take off 0.5 m, 3 s hover (matches demos), policy at 20 Hz.
  Latest-frame camera thread; action mask (forward/sideways/diagonals by default, `--allow`); EMA `--smooth`;
  lands at `--land-distance` (default = demos' mean forward distance), `--max-time`, `l`/Ctrl-C; `esc` =
  motor cut; holds if video stale >0.5 s, lands >2 s. `--dry-run`, `--record` (demo-format folder in `flight_logs/`).
- `ai_outputs/run_through.py`: guided steps for a flight session (camera live view with crop line -> `fly_policy.py --dry-run`
  -> short `--max-time 15` test flight -> repeatable full-course flights, all `--record`). Only builds fly_policy.py
  commands. `python ai_outputs/run_through.py --camera <i> --group <ch>` (`--ckpt`, `--smooth`, `--land-distance`).
- `ai_outputs/classifier/` (newer, image-only classifier; `ROOT = parents[2]`), outputs in `runs/<run_name>/`:
  - `models.py`: resnet18 / mobilenet_v3_small + 1x1 conv + `GridPool` (3x4) + MLP. `GridPool` is a
    hand-written AdaptiveAvgPool2d because MPS can't pool 5x8 -> 3x4. `action_names()` gives "fwd-left" etc.
  - `train.py`: inverse-sqrt class-weighted CE (`--loss ce` = plain), `robust_photometric_aug` on the
    normalized GPU batch (unnormalize -> brightness/contrast/gamma, YIQ hue rotation/saturation, grayscale
    p=0.2, blur -> renormalize; `--no-extra-aug`), AdamW, warmup + cosine, backbone LR x0.1. Writes best.pt /
    last.pt, log.csv, curves, confusion, gradcam, aug_examples, latency.json, summary.json. `--smoke` = quick check.
  - `predict.py`: `load_policy(ckpt)` -> callable(raw BGR 640x480) -> (vx, vy, vz, yaw_rate, probs);
    `python predict.py --ckpt ...` self-test (bit-exact vs the dataloader on synthetic data).
  - Written in parallel with the real-data runs; tested on synthetic demos only (97% val after 5 epochs),
    never trained on `il_dataset/`. Its defaults (resnet18, class weights) are what `models/RESULTS.md` found
    didn't help, so if used, start from `--arch mobilenet_v3_small`. Not needed for flying (`models/` is).
    ~12 s/epoch per 1,760 frames on MPS (M3 Pro); resnet18 measured 8.7 ms/frame CPU, 5.8 ms MPS on this Mac.
    Keep the Mac plugged in and run under `caffeinate -i`: a battery-powered run slept mid-training.

## Key decisions / lessons
- **Don't use global average pooling before the head.** It discards obstacle position. On synthetic
  data the global-pool model stayed at chance (39%), and SpatialPool reached 89% val.
- Flight preprocessing must equal training: always `preprocess_frame(raw_640x480_frame, stats['crop_top'],
  stats['image_size'])`. Any new preprocessing goes into one shared function.
- Don't feed absolute `x`/`y` state to the policy (it would memorize the training layouts).
- CPU latency measured in Claude's cloud workspace: resnet18 ~27 ms, mobilenet_v3_small ~12 ms,
  small_cnn ~4 ms per frame (budget 50 ms). Re-measure on the Mac (MPS may be faster).

## Trained models (Dec 2026)
- `models/` (tracked): `mnv3_all_regress.pt` (try first), `mnv3_all.pt` (classify fallback), `mnv3.pt`
  (held-out baseline), `RESULTS.md` (all runs + conclusions), `README.md` (fly commands).
  Without `il_dataset/`, pass `--land-distance 3.09` to fly_policy.py.
- Results: regression beat classification on same-steering-side on every split (+2.8 pts); label shift,
  resnet18, small_cnn, stronger regularization, class weights didn't help; `--smooth` 0.5-0.7 best.

## Status / next steps
Done (Dec 8-9 2026, on a teammate's Windows laptop): dataset checked, ~25 training runs, offline replay,
slide comparisons (classify vs regress, resnet18 / small_cnn vs mobilenet, with/without extra aug,
label shift, smoothing, 5 train/val splits). **Don't retrain to reproduce these**: use `models/`.
New training is only worth it with new demos (every model plateaus near 64% exact match).
`train.py` also has `--label-shift K` and `--train-all` (final model on every trial, saves last epoch).

Next:
1. Setup on this machine: `pip install pynput` in `mae345`; find the receiver's camera index.
2. Dry run: `python ai_outputs/fly_policy.py --ckpt models/mnv3_all_regress.pt --dry-run --smooth 0.5
   --land-distance 3.09 --camera <i>` while carrying the drone through the course; then the same with
   `models/mnv3_all.pt`. Watch: regression steering too gently near poles; classify flickering (try `--smooth 0.7`).
3. Real flights with `--record` (writes `flight_logs/`).
4. Optional but the only thing likely to beat the current models: own demos on the actual course.
   Full plan for the team: `ai_outputs/DATA_COLLECTION_PLAN.md` (own trials numbered from 39, only w/a/d keys,
   held-out test demos, flight A/B log). Summary:
   - Record with `python keyboard_control_IL.py --group <ch> --camera <i> --crop 110` (staff used 110;
     the recorder's default 80 works but wastes pixels; anything >110 would crop all staff demos more).
     15-20 clean, smooth flights, varied starts; delete bad ones (the model copies mistakes). A few with
     changed lighting / differently colored obstacles if possible (only real examples of demo-day conditions).
   - Baseline first, no training: `python ai_outputs/evaluate.py --ckpt models/mnv3_all_regress.pt
     --data imitation_data --trials <their trial numbers> --smooth 0.5` (compare same-steering-side to ~68% on staff data).
   - `train.py` reads one `--data` folder and trial numbers come from folder names, so merge into one folder:
     staff `trial_01..38` + own demos renumbered `trial_39...` (needs `il_dataset/` locally).
   - Check it helps: train regress on staff + ~2/3 of own demos, score on the remaining own demos vs the baseline.
   - Final: `python ai_outputs/train.py --data <merged> --arch mobilenet_v3_small --mode regress --train-all
     --epochs 9 --name mnv3_combined_regress` (hours on a CPU laptop, much faster on the Mac with `--device mps`; plugged in, `caffeinate -i`), copy to `models/`, update `models/RESULTS.md`.
5. Demo day: 2 nominal flights, 1 with a lighting change, 1 with different-colored obstacles; 4-5 slides
   (numbers in `models/RESULTS.md`).
The real-flight code path (cflib connect/takeoff/land) has not been run yet. Test it carefully, with
the emergency stop ready.
