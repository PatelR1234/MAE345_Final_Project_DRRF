# Data that is not in git

Large files live outside the repo. Everything else from the flights (per-step logs, settings, notes,
summary table) **is** in git under `flight_logs/`.

## Data zip: flight frames, own-demo frames, videos (Dec 10 2026)

- **Google Drive:** `MAE345_data_2026-12-10.zip` — LINK_PENDING
- Size 2,276,913,472 bytes (2.28 GB), 19,425 files. SHA-256
  `29a267d832c4129e86be882d646718e5e027e6e3260ae6c0c3f2bf942c061032`
- It holds exactly the files that `.gitignore` keeps out of these folders, with paths relative to the repo
  root (unzip there and everything lands in place next to the logs already in git):
  - `flight_logs/run_20261210_*/images/frame_XXXXXX.jpg`: what each of the 14 Dec 10 policy flights saw (top 110 rows cropped,
    20 Hz), matching `image_path` in that run's `data_log.json`. `flight_logs/FLIGHTS.md` says what happened.
  - `imitation_data/trial_02..43/images/` (no 22): frames of our own keyboard demos (crop 110, ~18 Hz), plus each
    trial's `trajectory.mp4`, `trajectory.gif`, `image_samples.png`. Logs/metadata/plots are in git.
  - `imitation_data/trial_01/images/`, `imitation_data/trial_22/images/`: **incomplete** demos (recorder never
    saved their logs): unusable, kept only for completeness. Delete them after unzipping.
  - `flight_logs/run_20261210_162227/trajectory.gif`; `flight_with_recording.avi`,
    `video_crazyflie_oldcamera.avi`, `anim.gif` (`camera_test.ipynb` Parts 4/6 outputs).

Restore (from the repo root, after downloading the zip):

```
shasum -a 256 MAE345_data_2026-12-10.zip     # should match the SHA-256 above
unzip -n MAE345_data_2026-12-10.zip          # -n: never overwrite files already here
rm -r imitation_data/trial_01 imitation_data/trial_22   # incomplete demos
```

Needed for: training on our demos (`imitation_data/`), replaying a flight or demo through a model,
`ai_outputs/final_straight.py`, videos for slides. Not needed to fly (`models/` is enough).

For Claude: with the Google Drive connector, search Drive for `MAE345_data` (or open the link above)
and download it with `download_file_content` if the connector allows a file this size; otherwise ask the
user to download it into the repo root. Don't commit the zip or the unzipped frames (`.gitignore`).

## Flight zip: Dec 12 2026 flight-test frames

- **Google Drive:** `MAE345_flights_2026-12-12.zip` — LINK_PENDING
- Size 563,344,000 bytes (563 MB), 7,085 frames (18 flights, 7,103 entries with folders). Stored uncompressed (JPEGs).
  SHA-256 `9e9a8def46f04be99a270b8ff7b4425fdb04f235dc46d1f066cda5fbda3276d2`
- Holds `flight_logs/run_20261212_*/images/frame_XXXXXX.jpg` for the 18 flights of Dec 12 (r4 x9, r3 x9; results and
  notes in `flight_logs/FLIGHTS.md`, logs in git). r3 was the flight-tested pick (`models/README.md`). Useful to replay
  the r3 / r4 flights (`ai_outputs/replay_flights.py`) or to see the failure cases (dithering in front of the box,
  long sideways slides) before recording more demos.
- Restore from the repo root: `shasum -a 256 MAE345_flights_2026-12-12.zip`, then `unzip -n MAE345_flights_2026-12-12.zip`.
- For Claude: search Drive for `MAE345_flights`.

## Training-only zip: our demos (Dec 10 2026)

- **Google Drive:** `MAE345_own_demos.zip` — LINK_PENDING
- Size 1,225,556,902 bytes (1.23 GB), 15,191 files. SHA-256
  `ec902771eb084db134b399cb921e928470996b68e292d2dfeb4f1b12b333f488`
- Only what training needs: `imitation_data/trial_XX/{data_log.json, metadata.json, images/}` for the 41 usable
  demos (trial_02..43 except 22). Same files as in the big zip; use this one when only training. Unzip at the
  repo root (`unzip -n`). Trials are numbered 02..43 and overlap the staff numbers: renumber when merging.

## Training zip: expert demos (Dec 13 2026)

- **Google Drive:** `MAE345_expert_demos_2026-12-13.zip` — LINK_PENDING
- Size 1,553,867,511 bytes (1.55 GB), 12,571 files. Stored uncompressed (JPEGs). SHA-256
  `b77a5b0d70d1a0d733d91952a861817f3da8666c798401851d52294af4cdf40c`
- Holds the full folders `imitation_data/trial_44..71` (28 demos: images, logs, metadata, plots, videos). They were
  flown on the cases the r3 pick fails: two narrow gaps, sloping pole walls, hovering in front of the box, sideways
  pole hits. Trial 56 has no state (x = y = z = 0): exclude it from training. Used by round r10
  (`ai_outputs/TRAINING_PLAN_asuszenbook.md`).
- Restore from the repo root: `shasum -a 256 MAE345_expert_demos_2026-12-13.zip` (Windows:
  `certutil -hashfile MAE345_expert_demos_2026-12-13.zip SHA256`), then `unzip -n MAE345_expert_demos_2026-12-13.zip`.
- For Claude: search Drive for `MAE345_expert_demos`.

## Training zip: expert demo trial 72 (Dec 14 2026)

- **Google Drive:** `MAE345_expert_demo_trial72_2026-12-14.zip` — LINK_PENDING
- Size 45,932,978 bytes (46 MB), 380 files (370 frames). SHA-256
  `97466f99e8de1b6e55a2ff7ec02479dae65af372c3298e0fce035af728c6e4fe`
- Holds the full folder `imitation_data/trial_72`: an expert demo on evaluation layout 7 (sideways moves right next to
  poles), the layout every model but r11 hit a pole on (`models/README.md`, Dec 14 evaluation). Logs are in git; this
  zip adds the frames and video. Include it with trials 44-71 as expert data.
- Restore from the repo root: check the SHA-256, then `unzip -n MAE345_expert_demo_trial72_2026-12-14.zip`.

## Training zip: own demos 73-92 + evaluation log (Dec 14 2026, evening)

- **Google Drive:** `MAE345_demos_73-92_2026-12-14.zip` — LINK_PENDING
- Size 878,287,681 bytes (878 MB), 7,221 files, stored uncompressed (JPEGs). SHA-256
  `e0ac02b649f27b6a377a1a0e1bede894bbac760dd53e288df0fd678cb3df9f70`
- Holds the full folders `imitation_data/trial_73..92` (20 demos recorded 21:38-22:33, after the side-to-diag evaluation:
  X patterns and 5-wide walls, 0-21% pure sideways steps) and `flight_logs/eval_2026-12-14.csv` (all evaluation flights).
  Every trial has state. Trials 86-88 stop short (1.45-2.11 m forward): keep or drop them deliberately.
  Logs are in git; this zip adds the frames and videos.
- Restore from the repo root: check the SHA-256, then `unzip -n MAE345_demos_73-92_2026-12-14.zip`.

## Merged training set (`il_merged/`, Dec 10 2026)

- `il_merged.zip` — not uploaded yet. Size 2,205,308,942 bytes (2.21 GB). SHA-256
  `917f2e074e3082bfabcecba81490eb9246ff438ca1126f18ba00c5721afcbdb4`
- Built by `node ai_outputs/merge_demos.js` from `il_dataset/` + `imitation_data/` (rebuild instead of
  downloading if you have both). 79 trials, 26,358 steps: staff `trial_01..38` unchanged, own
  `trial_02..43` (no 22) -> `trial_40..81` (+38), with the 2,447 mid-flight hover steps and 31 backward
  steps removed (masked in flight). Details per trial in `il_merged/MERGE_REPORT.json`.
- Unzip at the repo root (`il_merged/trial_XX/` directly). Train with `--data il_merged`.

## Staff demos (`il_dataset/`)

38 staff demos, 1.2 GB, needed only to train or replay: download link in `README.md`. Unzip so that
`il_dataset/trial_01 ... trial_38` sit directly in the repo root (watch for `il_dataset/il_dataset/`).
The zip (`il_dataset.zip`, 1.18 GB, 13,886 files) unpacks to exactly that with `unzip -n il_dataset.zip` at the root.
On this Mac it is in place since Dec 10 2026.
