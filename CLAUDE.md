# MAE345 Final Project: vision-based obstacle avoidance with imitation learning

Behavior cloning for a Crazyflie 2.1 Brushless with an analog FPV camera (Skydroid
5.8G receiver, seen as a 640x480 webcam). The policy flies from the start position to the goal region
through a pole course using only the camera. Course instructions: `README.md` if
present (it's the course's; the macOS notes there don't apply, see Environment).

## Environment
- **Windows**, PowerShell, VS Code. No course git repo: files were downloaded
  individually into this folder, which is its own git repo.
- Two conda envs:
  - `mae345`: data collection (`keyboard_control_IL.py`) and `camera_test.ipynb`. Has cflib, pynput.
  - `mae345-il`: PyTorch training + `train.py`, `evaluate.py`, `fly_policy.py`. Also has cflib, pynput.
- If the DataLoader errors on Windows ("spawn" / worker errors), use `--num-workers 0`.
- The receiver's camera index is often 1 on Windows (built-in webcam = 0). Check with notebook Part 1.
- `il_dataset/` (38 staff demos, 1.2 GB) lives here but is gitignored. It must contain
  `trial_01 ... trial_38` directly (watch for Windows nesting it as `il_dataset/il_dataset/`).

## Files
Course-provided (don't change their data format):
- `keyboard_control_IL.py`: fly with keyboard, record (image, state, action) at 20 Hz into `imitation_data/trial_XX/`.
- `analyze_il_data.py`: per-demo checks, plots, `trajectory.mp4`.
- `dataloader.py`: `create_dataloaders`, `CrazyflieILDataset`, `preprocess_frame`, `mean_forward_distance`.
  Crops every demo to the largest crop (staff = 110), trims idle frames, mirror augmentation
  with label flipping, trial-level train/val split, `get_stats()` to save with the model.
- `camera_test.ipynb`: camera / receiver setup.

Written in an earlier chat with Claude (tested only on SYNTHETIC demos, not yet on the real data or a drone):
- `policy_model.py`: shared network. Backbone (`resnet18` pretrained default, `mobilenet_v3_small`,
  `small_cnn`) -> **SpatialPool** (1x1 conv -> 3x4 adaptive avg pool -> flatten) -> MLP head.
  Optional state input via `config['state_keys']`.
- `train.py`: classification over the action set (default; label smoothing 0.1, sqrt class weights)
  or `--mode regress`. AdamW, backbone LR x0.3, cosine schedule. Extra training-only photometric
  augmentation (`strong_photometric_aug`: gamma/brightness/white balance, RGB channel permutation,
  grayscale, noise) for the demo-day lighting-change and recolored-obstacle flights. Saves best
  val balanced accuracy to `checkpoints/<name>.pt` = {model, stats, config, epoch, val, args}
  + `<name>_history.json`.
- `evaluate.py`: offline replay of val trials through the raw-frame path; accuracy, same-steering-side
  rate, `--video` overlays (green pilot, red policy) in `eval_videos/`.
- `fly_policy.py`: PID + estimator wait, arm, take off 0.5 m, 3 s hover (matches demos), policy at 20 Hz.
  Latest-frame camera thread; action mask (only forward/sideways/diagonals by default, `--allow`);
  EMA smoothing `--smooth`; lands at `--land-distance` (default = demos' mean forward distance),
  `--max-time`, `l`/Ctrl-C; `esc` = emergency motor cut; holds if video stale >0.5 s, lands >2 s.
  `--dry-run` (no drone), `--record` (writes a demo-format folder in `flight_logs/`).
- `POLICY_README.md`: usage.

## Key decisions / lessons
- **Don't use global average pooling before the head.** It discards obstacle position. On synthetic
  data the global-pool model stayed at chance (39%), and SpatialPool reached 89% val.
- Flight preprocessing must equal training: always `preprocess_frame(raw_640x480_frame, stats['crop_top'],
  stats['image_size'])`. Any new preprocessing goes into one shared function.
- Don't feed absolute `x`/`y` state to the policy (it would memorize the training layouts).
- CPU latency in Claude's cloud workspace: resnet18 ~27 ms, mobilenet_v3_small ~12 ms, small_cnn ~4 ms per frame (budget 50 ms).

## Status / next steps
1. `python dataloader.py` on the real data: check action set + counts.
2. `python train.py --name r18` (add `--num-workers 0` if needed). Look at the final confusion table.
3. `python evaluate.py --ckpt checkpoints/r18.pt --video`, then watch the videos.
4. `fly_policy.py --dry-run` while carrying the drone through the course, then real flights with `--record`.
5. Compare alternatives for the slides: classify vs regress, resnet18 vs mobilenet, with/without `--no-extra-aug`.
6. Demo day: 2 nominal flights, 1 with a lighting change, 1 with different-colored obstacles; 4-5 slides.
The real-flight code path (cflib connect/takeoff/land) has not been run yet. Test it carefully, with
the emergency stop ready.
