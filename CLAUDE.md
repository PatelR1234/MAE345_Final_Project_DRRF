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
    pynput installed (keyboard_control_IL.py and fly_policy.py need it).
  - `drone/`: a python 3.13 venv with cfclient + cflib (for cfclient / firmware flashing). Self-ignored,
    not tracked. It was created at `../F2026/drone` and moved, so its `bin/` scripts may point at
    the old path; recreate it if they break.
- Camera index: receiver is usually not 0 on a Mac with a built-in camera, and macOS can renumber
  cameras on replug. Check with notebook Part 1; `keyboard_control_IL.py` refuses non-640x480 cameras.
- `il_dataset/` (38 staff demos, 1.2 GB, crop 110) is only needed to train or replay, not to fly (link in README).
  It must contain `trial_01 ... trial_38` directly (watch for `il_dataset/il_dataset/` nesting).
  On this Mac since Dec 10 2026 (unzipped from `il_dataset.zip` at the root, 13,733 log steps).
- `train_data/` (git-ignored, rebuilt by `ai_outputs/merge_demos.py`): merged training folders whose logs point at
  the images in `il_dataset/` + `imitation_data/`; `train_data/heldout/` = own demos 8 19 30 41 (as trial_1XX).
- `.gitignore` ignores `il_dataset/`, `train_data/`, `*.zip`, `checkpoints/`, `eval_videos/`, `flight_logs/*/images/` (raw flight frames), `runs/`
  (not `imitation_data/`, not `models/`, not the rest of `flight_logs/`).
- **Data not in git** (flight camera frames, notebook videos; staff demos): see `DATA.md` for the Google Drive
  zip, its checksum and how to restore it into place.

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
the real demos (`models/`, `models/RESULTS.md`) and flown on the real course (Dec 10 2026, `flight_logs/FLIGHTS.md`). Keep new AI-written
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
  motor cut; holds if video stale or receiver static (`frame_is_static`) >0.5 s, lands >2 s. `--dry-run`, `--record`
  (demo-format folder in `flight_logs/`, settings + stop reason in its metadata.json, battery `vbat` per step).
  Safety checks: estimator wait times out at 30 s; arming confirmed via `supervisor.info`; aborts if height <0.3 m
  after takeoff; stops when telemetry stops for 1 s (radio link lost).
  Dec 13 options, OFF by default (offline tests: `ai_outputs/fly_options_offline.py`, `training_results/fly_options/SUMMARY.md`):
  `--stall-land X` lands where it is once travelled >= X and it gained < `--stall-dx` (0.05 m) in `--stall-time` (3 s)
  (replay of the Dec 13 logs at 2.8: fires on the 5 flights that dithered at the box, saving 1-14 s; on no clean flight);
  `--hysteresis M` keeps the current side / forward unless the other side's smoothed probability beats it by > M
  (Dec 10 flight frames: M 0.1 cuts L/R flips 45-61%; pilot agreement unchanged on own/expert demos, r3 −2.4 net
  on the other team's). Both saved in metadata `flight`; flight_summary.py's `options` column shows them.
  Dec 14 option, OFF by default (`--side-penalty 0`): `--side-penalty P` subtracts P from the smoothed probability of the
  two pure sideways moves before the pick, so the same-side diagonal wins close calls (pure sideways is blind: the camera
  can't see a pole beside the drone; models fly it 26-41% of flight steps vs ~12% for our pilots, and logged pole hits are
  on sideways moves). No retraining needed. Offline (`fly_options_offline.py hyst --side-penalties ...`, own held-out
  8 19 30 41, `training_results/side_penalty/heldout_own.json`): held-out r12 net 57.7 -> 56.9 (P 0.2) / 56.7 (P 1), wrong-way
  unchanged. Not flown yet: A/B on a crowded layout (try 0.2, then 1) before using it; P 1 can push forward into a pole dead ahead.
- `ai_outputs/evaluate_policies.py` (Dec 13): benchmark any number of checkpoints on `train_data/heldout` + `heldout_other`
  (+ `--val-split DIR`): loss/acc, per-class P/R + confusion, turn recall / same-way / wrong-way, action mix, jitter, flight-mode
  (mask + EMA 0.7) versions, 6 perturbations (dark, bright, hue, chswap, static, analog scanline), CPU latency; SEEN flag for
  `*_all` training data. Ranks by net correct turns (same - wrong), since wrong-way alone rewards never turning.
- `ai_outputs/hil_dry_run.py` (Dec 13): hand-held receiver test with fly_policy's camera / PolicyRunner / static hold, annotated
  live preview, `eval_videos/hil/<time>/` (preview.mp4, steps.csv, summary.json); `--source` replays saved frames.
- `ai_outputs/flight_summary.py`: builds `flight_logs/FLIGHTS.md` + `flights.csv` from every `flight_logs/run_*` and
  `flight_logs/notes.json` (what was seen: result, miss). `--last --result ... --miss ... --note ...` annotates a run.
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
- **Dec 11, Windows laptop (CPU), independent of the Mac run**: `models/mnv3_combined.pt` (staff + 41 own, from ImageNet,
  5 ep) and `models/mnv3_own.pt` (own only); `models/RESULTS_own_demos.md`. Replay of the real misses: 91.6% / 96.0%
  toward the box, same tier as the Mac picks (89.7-92.2%), so they are a cross-check; fly the Mac picks first.
  Its own tools: `ai_outputs/build_combined.py` (merge, like merge_demos.py), `ai_outputs/score_folds.py` (2 folds of
  8 held-out own demos; different from score_heldout.py's 8 19 30 41), `ai_outputs/own_demos_queue.py`.
- `models/` (tracked): `mnv3_all.pt` (classify: **the one to fly**, see Real flights), `mnv3_all_regress.pt` (regress), `mnv3.pt`
  (held-out baseline), `RESULTS.md` (all runs + conclusions), `README.md` (fly commands).
  Without `il_dataset/`, pass `--land-distance` (2.7 on the Dec 10 course) to fly_policy.py.
- Offline results: regression beat classification on same-steering-side on every split (+2.8 pts), but flew worse; label shift,
  resnet18, small_cnn, stronger regularization, class weights didn't help; `--smooth` 0.5-0.7 best.

## Real flights (Dec 10 2026, this Mac): setup and lessons
- Camera 0 = receiver (640x480; built-in + iPhone are 1 and 2). Drone radio group 3 (`radio://0/3/2M`).
- Command used: `python ai_outputs/fly_policy.py --ckpt models/mnv3_all.pt --group 3 --camera 0 --smooth 0.7
  --land-distance 2.7 --max-time 25 --record`. All flights + notes: `flight_logs/FLIGHTS.md` (raw frames not in git).
- **Classification beats regression on the real course** (opposite of offline): regression steered weakly
  (max |vy| 0.15, 9-17% of steps) and missed 2 ft left; classification dodges every pole with full 0.2 m/s moves.
  The user chose to stick with classification (`mnv3_all.pt`, `--smooth 0.7`).
- **This course is shorter than the staff course**: landing at 3.09 m hits the net. 2.6-2.7 m lands at the box.
- Results (classify, valid runs): 2 goals; misses were all on the final straight (left/short from the old start,
  right from a start 0.3 m right, left when slid forward). It goes around poles fine but **never aims for the box**:
  the staff demos don't show this course's goal. Route depends strongly on the exact start spot. Fix = own demos.
- **Final-straight analysis** (`python ai_outputs/final_straight.py`, needs the flight frames from the zip; sheets +
  `paths.png` + `summary.csv` in `eval_videos/final_straight/`): from x = 1.6 m the box is clearly in view in every
  miss, and the model's probabilities already lean the right way (left misses: P(right side) 0.25-0.31 vs P(left)
  0.09-0.14; right misses: P(left) 0.20-0.23 vs P(right) 0.07-0.10), but F (~0.5-0.6) wins the argmax, so it flies
  straight (0-3% steering) and keeps the lateral offset left over from the poles. It knows where the box is but too
  weakly: own demos that steer onto the box from 1.6 m (from left and right offsets) are the fix.
- Start spot: the flow sensor can't track the **white tape**: estimator never settles. Keep the drone's center on turf.
- Jumpy height (runs 4, 7) was NOT the battery (run 8 on 3.48 V was steady). Unexplained; watch `z_std` in FLIGHTS.md.
- Low drone battery (<3.7 V at rest) -> video static/colour breakup, radio link loss, brownouts. Charge to >= 3.9 V.
- Mac on battery at 1% throttled inference to 121 ms (2.8 s stalls): fly with the Mac plugged in.
- After a motor cut + drop, the drone armed but motors reported 0 RPM and the firmware disarmed at its 2 s
  `supervisor.spinupTimeout` (`canFly` never set); fixed by hand on the hardware. Diagnose with `supervisor.info`, `rpm.m1-4`.
- **`esc`/`l` do NOT work when fly_policy.py runs under Claude Code** ("This process is not trusted": no Input
  Monitoring for that app). Stops there = land distance / `--max-time` / safety checks. Run from a Terminal with
  Input Monitoring + Accessibility for working keys (required for keyboard_control_IL.py).

## Own demos (`imitation_data/`, recorded Dec 10 2026, reviewed)
- 43 folders `trial_01..43` (numbered from 1, NOT 39: renumber (e.g. +38 -> `trial_40..81`) when merging with the
  staff demos `trial_01..38`). 41 usable.
  Logs/metadata/plots in git; frames + videos in the Drive zip (`DATA.md`).
- `trial_01`, `trial_22`: incomplete (images only, no data_log.json / metadata.json): exclude / delete.
- 02-20 OK: every log step has its image, crop 110, ~18 Hz (max gap 230 ms), height steady (z std <= 0.016),
  no static frames, all end 2.6-3.2 m forward at the net (over the box). Keys: w / a / d + diagonals.
- To handle at training time: long mid-flight hovers (no key) in 02, 03, 11, 15 (15-18 s, ~40-50% of frames),
  14 and 16 (~10 s): only leading/trailing idle is trimmed by the dataloader, so drop mid-flight idle steps
  for these demos (hover is masked in flight). Backward key in 02 (25 steps) and 06 (2): drop those steps too.
- Starts are mostly within +-0.16 m of center (only 08 at -0.28 m): few off-center starts that steer back.
- 21-43 (second batch) OK too, smoother: mid-flight idle <= 1.5 s except 21 (3.6 s); backward key in 21 (4 steps);
  40 ended short (2.54 m forward vs 2.7-3.2 for the rest): check it ended over the box. Starts -0.14..+0.14 m.

## Overnight training (Dec 10-11 2026): two laptops
Plans: **`ai_outputs/TRAINING_PLAN_m3mac.md`** (this Mac) and **`ai_outputs/TRAINING_PLAN_asuszenbook.md`** (ASUS Zenbook,
RTX 4070, Windows). One command each: `python ai_outputs/training_queue.py --machine m3mac|asuszenbook`
(resumable; results in `training_results/<machine>/SUMMARY.md`, best 3 -> `models/<machine>__<run>.pt`).
- Mac = fine-tune `mnv3_all.pt` (`train.py --init`, lr 1e-4) on own / staff+own demos; Zenbook = from ImageNet on
  staff + own demos x1 / x3 / x5, + a 12-epoch run. All classify mnv3, crop 110.
- Ranking: `score_heldout.py` on held-out own demos 8 19 30 41 with the flight mask + smooth 0.7.
  score = (side + steer_final) / 2. Baseline mnv3_all: side 61.3, poles 70.0, steer_final 31.5, score 46.4
  (regress: steer_final 9.9, matches its weak flights). 1-epoch smoke tests already reach ~70-73: held-out demos
  are from the same session, so numbers are optimistic; use them to rank, flights to decide.
- Mac speed: 64 s/epoch on staff + own (23.6k samples), 46 s/epoch own only, ~20 s to score a checkpoint.
- **Mac results (Dec 11, `training_results/m3mac/SUMMARY.md`)**: 55 runs in 3.5 h. Best eligible recipe = fine-tune
  mnv3_all on staff + own x1 for 6 epochs (`ft_comb1_e6`, mean score 71.9 vs 46.4). From-scratch and own x3 aim better
  but lose pole steering on held-out demos. Replay of the real misses (`ai_outputs/replay_flights.py`): new models steer
  toward the box on 85-94% of final-straight frames (mnv3_all 9.5%), never away. Fly order: `models/m3mac__ft_comb1_e6_alldata_s21.pt`,
  `models/m3mac__ft_comb1_e6_s11.pt`, `models/m3mac__scratch_comb1_e7_alldata_s20.pt`; fallback mnv3_all. Watch for overshoot.
- **Zenbook result (Dec 11, 44 runs, `training_results/asuszenbook/SUMMARY.md`, `models/RESULTS.md` last section):**
  steer_final 31 -> ~80 in every recipe, but poles 70 -> 59-66, so none passed the queue's 3-point pole tolerance
  and it copied nothing. Copied by hand to flight-test: `models/asuszenbook__scratch_comb1_e7_s12.pt` (best,
  77.75) and `models/asuszenbook__ft_comb3_e3_s2.pt` (best poles, 66.8). x3/x5 own weight and 12 epochs = seed noise.
  Round 2 = fine-tunes on own x2 / x1 10 ep / x3 lr 5e-5 (the poles vs steer middle) (`--machine asuszenbook_r2`). Zenbook: use `C:\Users\patel\miniconda3\envs\mae345\python.exe`
  (plain `python` has no torch) and `--num-workers 12` (4 workers left the GPU idle; 12 halved run times:
  ~36 s/epoch comb_1, ~65 s/epoch comb_3).
- **Zenbook round 2 (Dec 11 evening, 53 fine-tunes, `training_results/asuszenbook_r2/SUMMARY.md`)**: own x2 / x1 10 ep /
  x3 lr 5e-5 all land at score ~72, poles ~67, steer_final ~73-74: same tier as the Mac's ft_comb1_e6. Every recipe
  sits on one poles vs steer_final line, so more training recipes won't help: fly to decide. 5 models -> `models/asuszenbook_r2__*.pt`.
- **Zenbook robustness rounds r3 (Dec 12, 70 runs, `training_results/r3/SUMMARY.md`, `models/RESULTS.md` last section)**:
  `ai_outputs/robust_aug.py` = one GPU transform (distortion, lighting gradient/band, gain/contrast/gamma, hue/sat,
  white balance, blur/noise/static) used by `train.py --aug robust` (also `--cutout`), `make_synthetic.py` (re-rendered
  demos in `synthetic_data/`, git-ignored, rebuild with `--variants 2`) and `score_robust.py` (held-out demos under 7
  fixed corruptions -> robust / combined score). Queue: `ai_outputs/robust_queue.py --round A|B|C|D --until HH:MM`.
  `ai_outputs/soup.py` averages checkpoints. Findings: the robust aug gives +2 clean / +1.5 robust over the default
  aug (best recipe = fine-tune mnv3_all, staff + own x1, 9 epochs, `--aug robust`: combined 74.5 vs 72.5); synthetic
  demos, soups, label smoothing / dropout / cutout / stronger aug / more epochs = seed noise. 5 models -> `models/r3__*.pt`
  (fly first: `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt`). Replay of the Dec 10 misses (Dec 12, Windows laptop, table in `models/README.md`): r3 models 92-95% toward the box
  (r3 ls2_alldata_s21 best, 95.4%), Zenbook r1/r2 86-93%, Mac pick 92.2%, mnv3_all 9.5%; none ever steers away.
- **Zenbook round r4 (Dec 12 afternoon, 24 runs, `training_results/r4/SUMMARY.md`, `models/RESULTS.md` last section)**:
  `ai_outputs/unseen_corrupt.py` = 6 corruptions no augmentation makes (jpeg, pixelate, flare, stripes, tint, fog;
  `make_synthetic.py --unseen` -> `train_data/heldout_u_*`); `score_robust.py` now also gives unseen and
  total = (clean + robust + unseen) / 3. `train.py`: `--aug robust2` (+ motion blur, hard shadows, resolution drop,
  colour mixing), `--consistency W`, `--distill CKPT --distill-weight W`. `robust_queue.py --round E --out r4`.
  Findings: best = robust2 + consistency (total 74.3 vs r3 74.1; unseen pole agreement 66.2 vs 62.3); distilling from
  r3's best holds poles best; distilling from mnv3_all brings back its weak aim at the box. Hard window-stripe shadows
  are the weakest case for every model (~60). Fly first: `models/r4__ft_comb1_e9_rob2_cons_alldata_s20.pt`. r4 replayed on the Dec 10 misses (Mac, Dec 12): 92-96% toward the box, `..._alldata_s20` 95.8% (top but `mnv3_own` 96.0%).
  Flight order (before flying): r4, r3, m3mac pick 1; fallback mnv3_all.
- **Real flights Dec 12 (Mac, group 3, camera 0): `models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt` is THE flight-tested pick**:
  7 goals / 8 flights on 6 different 5-pole layouts, 0 pole hits (1 miss: slid left into the side wall). r4: 3 / 7, 2 hits,
  stalls at a pole on the box's front edge. Command: `--smooth 0.7 --land-distance 3.0 --max-time 25 --record`.
  Weak spots: dithers left/right in front of the box (twice ran to 25 s at 2.7-2.9 m, still in the box); can slide far
  sideways from some starts. `fly_policy.py --commit S` (block the other side for S s after a sideways move) tried once: no help, off by default.
  Hardware lessons: estimator won't settle if flow squal ~0 / zrange 0 on the ground (drone on tape, grass pressing
  the deck, just moved): reseat on turf, wait 5 s. pynput now works under Claude Code: any 'l' typed on the Mac lands the
  drone (don't type during flights). Spare batteries read only 3.74-3.77 V when "new": charge fully (>= 4.1 V).
- **Zenbook round r5 (Dec 12-13 overnight, 64 runs, `training_results/r5/SUMMARY.md`, `models/RESULTS.md` last section)**:
  another team's demos (`all_traj.zip`, extracted to `other_team_data/`: git-ignored, don't push; 60 trials, same format,
  room and goal box, other pole layouts/colours; 26 and 33 bad estimates, excluded). `ai_outputs/inspect_demos.py` =
  read-only per-trial check. `merge_demos.py --other DIR` (trials 7000+, `--other-repeat`, held out 5 15 24 40 50 57 ->
  `train_data/heldout_other`), `score_robust.py` adds `other` and total4, `robust_queue.py --round F|G --out r5`.
  Findings: their data gives a small gain on our held-out demos under corruptions (total 75.1 vs r4 74.8, unseen pole
  agreement 68 vs 66); best = fine-tune the r4 model 4 epochs at lr 5e-5 on staff + other x1 + own x2. It lowers pole
  agreement on their own held-out trials (63 -> 57), but that metric is noisy route choice. Offline only: r5 is
  fine-tuned from r4, which flew worse than r3 on Dec 12, so r3 stays the pick; flight-test
  `models/r5__ftr4_othown2_e4_r2c_alldata_s20.pt` (same command as r3) before trusting it. Not replayed on the misses.
- **Zenbook round r6 (Dec 13 midday, `training_results/r6/SUMMARY.md`, `models/RESULTS.md` last section): overfitting
  check.** `ai_outputs/overfit_check.py` scores our held-out demos AND the other team's (`train_data/heldout_other`,
  out-of-distribution for any model not trained with `--other`), with **wrong-way** = % of pole-section frames where
  the pilot steered and the policy steered the opposite way (style-independent: their pilot steers 45% vs our 30%),
  plus `--ensemble`. `train.py --save-every` saves every epoch. Findings (Codevilla 2018/2019 motivated): our held-out
  set can't tell r3 from r4, the other team's can, and it matches the Dec 12 flights (wrong-way r3 8.7% vs r4 13.2%
  over 6 seeds each; flown r3 9.5%, r4 13.4%). Stronger aug and the consistency loss hurt out of team; 15 epochs
  instead of 9 helps (7.0%, pole agreement 68.0 vs 66.0, 4 seeds); SWA and weight decay = noise. 15 epochs at `--aug-strength 0.6`: wrong-way 4.5% (3 seeds) but weaker
  box aim: next recipe to try (no all-data model yet). Rank new recipes by
  other-team wrong-way over >= 4 seeds, not by our held-out score. Flight-test next to the r3 pick:
  `models/r6__ft_comb1_e15_rob_ls2_alldata_s20.pt` (not flown yet). Dec 10 replay (frames now on the Zenbook): every r3-r6
  model 91-96% toward the box, r4 included: that replay can't rank flight quality.
- **Real flights Dec 13 (Mac): r3 stays the pick; new settings `--land-distance 3.15 --max-time 35`** (3.0 landed
  0.5 ft short every time). A/B: r6 stuck twice where r3 passed; r5, r7, `mnv3_combined` no better. Every model fails
  the same 4 cases: two equal narrow gaps, sloping pole walls, dithering in front of the box (2.6-3.1 m), sideways moves
  into poles it can't see. Expert demos for these: own trials 44-71 (56 has no state, exclude), zip in `DATA.md`.
  `merge_demos.py --expert-from 44 --expert-repeat R --expert-holdout ...`. Next: round r10 (fine-tune the r3 pick on
  them, `--no-hover-weight`), `ai_outputs/TRAINING_PLAN_asuszenbook.md`. Takeoff below 3.7 V is unsafe: swap batteries.
- **Dec 13 evening: r8 (`models/r8__ft_comb1thr_e9_rob_ls2_s1.pt`, + third room's demos) flew 8 / 10 into the box and passed 2
  layouts r3 failed; r3 and r8 are the two to fly (`--land-distance 3.15 --max-time 50`, table in `models/README.md`). r8 is
  weaker offline on re-coloured / red-blue-swapped frames: `--aug robust` dropped the RGB permutation; `--aug both` restores it.
  Round r11 (after r10) = r8 + expert demos + `--aug both`, gated on colour / low-light / expert-case scores.
  Zenbook task (same plan): add `fly_policy.py --stall-land X` (land when stalled near the box) and `--hysteresis M`
  (left/right tie-break), both off by default, tested offline on the Dec 13 logs; the Mac flight-tests them.
- **Zenbook round r10 (Dec 13 evening, 14 runs, `training_results/r10/SUMMARY.md`)**: winner = the plan's main bet, fine-tune
  the r3 pick 4 epochs lr 5e-5 on staff + own + expert ×2 (`ftr3_exp2_e4`): held-out expert net 47.5 vs r3 40.9 (all 4
  seeds), other-team wrong-way 3.5 vs 4.8, 0% hover. Expert ×3 = same, slightly worse elsewhere; r3's recipe from
  mnv3_all scores best on expert (50.8) but loses 5 net on our held-out demos. Fly next vs r3:
  `models/r10__ftr3_exp2_e4_alldata_s21.pt` (not flown).
- **Zenbook round r11 (Dec 13 night, 20 runs, `training_results/r11/SUMMARY.md`)**: r8 / r3 / mnv3_all + expert ×2 + third room,
  `--aug both`. No recipe passed every gate. `--aug both` fixes red/blue on our demos (r8 −3.6/−5.0 -> ~0), and expert net is
  ~50 (r8 45.9). But every 0%-hover model (r10, r11) loses 3.5-5 under hue on the other team's demos, and third-room net
  fell 62 -> 54. Fly next vs r8: `models/r11__ftr8_exp2thr_both_e4_alldata_s21.pt`, then `r11__ftall_exp2thr_both_e12_alldata_s21.pt`.
- **Zenbook round r12 (Dec 14 overnight, 26 runs, `training_results/r12/SUMMARY.md`, plan `PLAN.md`)**: from mnv3_all, 12 epochs,
  `--aug both --no-hover-weight`, staff + own x2 + expert x1 + third x3 (`scr_b21t3_e12`). Held-out mean all7 net 56.8 vs r3 50.0 /
  r8 53.1 (every seed); +7 other team, +8.5 expert, near-zero perturbation drop; still −4.7 vs r8 on the third room. Expert x2,
  fine-tuning r8 and 2-teacher distillation (`train.py --distill A B`) were no better. Fly next vs r8:
  `models/r12__scr_b21t3_e12_alldata_s20.pt` (not flown). Round r13 (`ai_outputs/r13_queue.py`) = same data on resnet18 /
  mobilenet_v3_large (`--arch mobilenet_v3_large` added).
- **Zenbook round r13 (Dec 14 morning, `training_results/r13/SUMMARY.md`)**: r12's data on resnet18 / mobilenet_v3_large from
  ImageNet, 15 epochs: mean all7 52.3 / 53.6 vs r12 56.8. Best on expert cases, much weaker on third room / other team (memorizes
  the training rooms). mnv3-small stays the architecture; `models/r13__mnv3l_*` are backups only.
- **Zenbook round r14 (Dec 14, 22 runs, `training_results/r14/SUMMARY.md`)**: **weight soups** (`ai_outputs/soup.py`) of r12's
  recipe beat every member: held-out 4-seed soup 58.7 mean all7 (seeds 56.8; r3 50.0, r8 53.1), only gap = third room −2.3 vs r8.
  Recipe changes (hover in loss, distill r8 / r3+r8, third x5, 18 epochs) did not beat it as soups. In flight (Dec 14 eval below)
  the held-out soup tied r12, so **r12 stays the pick**; `models/r14__scr_b21t3_e12_alldata_soup4.pt` (4 all-data seeds averaged,
  not flown) is the next one to A/B against r12. Training is deterministic per seed.
- **Flights Dec 14 (not logged in `flight_logs/`)**: r12 (`models/r12__scr_b21t3_e12_alldata_s20.pt`), r10 and the r14 soup
  (`models/r14__soup_r12x4.pt`, offline 58.7) were flown; **r12 flew best so far and is the pick** (same command as r8).
  The soup's offline gain did not show in flight.

### Dec 14 2026 evaluation (see models/README.md)
- Six policies numbered 1-6 (r14 soup, r12, r10, r11, r3, r8) flown on layouts 1-8 with `--stall-land 2.8 --hysteresis 0.1`;
  results in `flight_logs/eval_2026-12-14.csv`. The new models (r14, r12, r10, r11) beat r3 and r8; layout 7 (sideways
  past poles) is still the shared failure, only r11 passed it first time.
- Fast evaluation: `python ai_outputs/eval_loop.py` in the user's own Terminal (type a model number, then the result).
  It is much faster than flying through Claude (Claude's turn took ~75 s of each ~2 min). No frames are saved.
- If the Crazyradio says "No such device", unplug and replug it (happened after a killed flight process).

- **Layout-7 quick retrain (Dec 14 evening, `training_results/l7/SUMMARY.md`)**: `ai_outputs/l7_quick.py` fine-tunes r12 / r11 / r10 / r8
  3 epochs from their own checkpoints + `trial_72` x8 (18 min total) -> `models/l7__*_ft_e3.pt` (not flown). Old models already
  followed trial_72's turns (74-83 net, 0 wrong-way): layout-7 hits likely come from off-path positions; record more layout-7 demos.

- **Own-data reinforcement (Dec 14 evening, `training_results/own/SUMMARY.md`)**: `ai_outputs/own_quick.py` = l7 models + 3 epochs with
  one more copy of all 69 own demos. Other-team net: r11 +4.3 (`models/own__r11_ft_e3.pt`), r10 +1.6; r12 no gain, r8 −6 third room.
  Fly order: `l7__r12_ft_e3` vs r12, `own__r11_ft_e3`, then `own__r10_ft_e3` / `l7__r8_ft_e3` (none flown yet).

- Dec 14 evening, `--side-to-diag` sweep (eval CSV, numbers 12-19): a high value (0.8 / 1, never pure sideways) passed X
  patterns but failed the 5-wide wall; 0.4 hit a pole on an X. 0.45 (r11 and l7 r12) passed every X and the one wall it
  flew; 0.47 passed X too (one "missed"). Few flights per setting: try 0.45 first. Then demos 73-92 were recorded
  (X patterns / walls), zip in DATA.md.

- **X / wall retrain (Dec 14 night, `training_results/xw/SUMMARY.md`)**: `ai_outputs/xw_quick.py` = l7 r12 / own r11 / own r10 + demos
  73-92 x4 (walls 73-78, X 79-85, recovery / landing pole 89-92; 86-88 dropped, short). `ai_outputs/side_eval.py` replays held-out
  demos in flight mode: blind pure sideways in the held-out X 50% -> 5%, wall slide kept (~62%), wall wrong-way 24% -> 2%;
  other-team net unchanged. Fly with NO side option: `eval_loop.py` 20 = `xw__r12_ft_e3`, 21 = `xw__r11_ft_e3`, 22 = `xw__r10_ft_e3` (not flown).
- **Walls quick retrain (Dec 14 late, Windows CPU, `training_results/walls/SUMMARY.md`)**: `ai_outputs/walls_quick.py` fine-tunes r12 / r10
  2 epochs lr 5e-5 on own demos 73-92 x3 (held out 76 79 85 90) + half the older own demos -> `models/walls__r12_ft_e2.pt` (best),
  `walls__r10_ft_e2.pt`. Held-out wall/X demos: wrong-way 10.6% -> 1.3%, net 57.5 -> 65.9 (r12, side-to-diag 0.45); own4 unchanged.
  Not checked on expert / third / other-team sets (no frames on that laptop). `--side-penalty` alone hurts at walls (pushes to
  forward): keep it 0 and use `--side-to-diag 0.45`. eval_loop #23 (walls r12 + 0.45), #24 (walls r10 + 0.45), #25 (walls r12 plain).
  Independent CPU cross-check of Raj's xw retrain (same demos, less data): fly xw (#20-22) first, these as backup.

- **Frozen backbones on Adroit (Dec 15, `training_results/frozen_adroit/SUMMARY.md`)**: `ai_outputs/frozen/` = separate
  pipeline (train_policy / evaluate_policies / hil_dry_run / fly_policy + `adroit/` Slurm scripts) for a frozen DINOv2 ViT-S/14 or
  Depth Anything V2 Small backbone + 3x4 grid head, cached-view training on b21t3. Mean net 53.4 / 53.2 vs r12 57.3; weaker under
  static / bright / chswap and much weaker on the other team's demos (44-62 vs 69); CPU 64 / 84 ms on Adroit (over 50 ms). Not
  flown, checkpoints left on Adroit (`/scratch/network/rp1080/mae345-il/checkpoints/`). r12 stays the pick over them
  (in flight: the l7 r12 version with side-to-diag 0.45, next line).
  Adroit: key auth works but every login still needs Duo (no non-interactive SSH from Claude Code); the user runs ssh/scp.
- **Dec 15 2026 pick: eval #18 = `models/l7__r12_ft_e3.pt --side-to-diag 0.45`** (with `--smooth 0.7 --land-distance 3.15
  --max-time 50 --stall-land 2.8 --hysteresis 0.1`): ok on all 8 systematic layouts (9 flights). Backups: xw__r12 /
  xw__r11 / xw__r10 (no side option, 2.71). Table in models/README.md, log `flight_logs/eval_2026-12-14_layouts.csv`.
- **Overnight Dec 15 (`training_results/n15/SUMMARY.md`)**: `ai_outputs/flight_bench.py` = offline benchmark using
  PolicyRunner's exact flight rule (mask, EMA, side-to-diag, hysteresis) on held-out demos, the 13 artificial
  corruption sets and the logged Dec 10 flight frames (`--flights`). 0.45 raises net by 3-5 everywhere (agrees with the flights).
  The X / wall retrains lose robustness (hard stripes: xw 55, walls 54 vs l7__r12 72); more copies of demos 73-92 = more loss.
  Recipe search (`ai_outputs/n15_queue.py`): l7__r12 + demos 73-92 **x2**, 3 epochs keeps the wall fix (held-out wrong-way
  9.0 -> 3.2) with less loss (stripes ~66). `--aug both2` (new: + hard shadows) and distilling from l7__r12 didn't help.
  Not flown: eval_loop **26 = `models/n15__x2_soup4.pt --side-to-diag 0.45`** (4-seed soup), 27 = `n15__x2_e3_s2.pt` + 0.45.
  A/B 26 vs #18 on wall / X / left diagonal; keep #18 unless 26 is at least as clean.

- **Final demo Dec 15 2026: 3 of 3 runs, 100%**, with #18 (`l7__r12_ft_e3.pt --side-to-diag 0.45`, flight settings
  above). Log `flight_logs/eval_2026-12-15.csv`; summary in models/README.md.

## Status / next steps
Done (Dec 8-9 2026, on a teammate's Windows laptop): dataset checked, ~25 training runs, offline replay,
slide comparisons (classify vs regress, resnet18 / small_cnn vs mobilenet, with/without extra aug,
label shift, smoothing, 5 train/val splits). **Don't retrain to reproduce these**: use `models/`.
New training is only worth it with new demos (every model plateaus near 64% exact match).
`train.py` also has `--label-shift K` and `--train-all` (final model on every trial, saves last epoch).

Next:
1. Record own demos on this course (steps given Dec 10): `python keyboard_control_IL.py --group 3 --camera 0 --crop 110`
   from the user's Terminal, trial numbers from 39. Keys u (takeoff, records after 3 s hover), w / a / d only
   (no yaw/vertical/backward/hover: masked in flight), l = save + land (press over the box: that's where the model
   learns to stop), n = discard. 15-20 clean demos: ~6 from the old start, ~4 from 0.3 m right and ~4 from 0.3 m left
   that come back to the box, a few late corrections onto the box, a few with lighting / pole-colour changes.
   Full team plan: `ai_outputs/DATA_COLLECTION_PLAN.md` (held-out test demos, flight A/B log; updated after
   the Dec 10 flights: classify baseline, land 2.7, Terminal for keys).
2. Baseline on them: `python ai_outputs/evaluate.py --ckpt models/mnv3_all.pt --data imitation_data --trials 39 ... --smooth 0.7`.
3. Retrain classify on staff (`il_dataset/`, download from README link; not on this Mac yet) + own demos merged into
   one folder (`trial_01..38` + `trial_39..`): check on held-out own demos first, then `--train-all`,
   `--mode classify --arch mobilenet_v3_small --device mps` (Mac plugged in, `caffeinate -i`). Copy to `models/`,
   update `models/RESULTS.md`, fly with the same command, record + annotate with flight_summary.py.
4. Demo day: 2 nominal flights, 1 with a lighting change, 1 with different-colored obstacles; 4-5 slides
   (numbers in `models/RESULTS.md`, flights in `flight_logs/FLIGHTS.md`).
