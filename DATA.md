# Data that is not in git

Large files live outside the repo. Everything else from the flights (per-step logs, settings, notes,
summary table) **is** in git under `flight_logs/`.

## Data zip: flight frames, own-demo frames, videos (Dec 10 2026)

- **Google Drive:** `MAE345_data_2026-12-10.zip` — LINK_PENDING
- Size 1,427,534,558 bytes (1.43 GB), 12,564 files. SHA-256
  `42c6f2f35b199bf65a20058b532b92282cb7e47e56d501ce6e8a7582fea3e2e9`
- It holds exactly the files that `.gitignore` keeps out of these folders, with paths relative to the repo
  root (unzip there and everything lands in place next to the logs already in git):
  - `flight_logs/run_*/images/frame_XXXXXX.jpg`: what each of the 14 policy flights saw (top 110 rows cropped,
    20 Hz), matching `image_path` in that run's `data_log.json`. `flight_logs/FLIGHTS.md` says what happened.
  - `imitation_data/trial_02..20/images/`: frames of our own keyboard demos (crop 110, ~18 Hz), plus each
    trial's `trajectory.mp4`, `trajectory.gif`, `image_samples.png`. Logs/metadata/plots are in git.
  - `imitation_data/trial_01/images/`: an **incomplete** demo (recorder never saved its log): unusable,
    kept only for completeness. Delete the folder after unzipping, or training/loading may trip on it.
  - `flight_logs/run_20261210_162227/trajectory.gif`; `flight_with_recording.avi`,
    `video_crazyflie_oldcamera.avi`, `anim.gif` (`camera_test.ipynb` Parts 4/6 outputs).

Restore (from the repo root, after downloading the zip):

```
shasum -a 256 MAE345_data_2026-12-10.zip     # should match the SHA-256 above
unzip -n MAE345_data_2026-12-10.zip          # -n: never overwrite files already here
rm -r imitation_data/trial_01                # incomplete demo
```

Needed for: training on our demos (`imitation_data/`), replaying a flight or demo through a model,
`ai_outputs/final_straight.py`, videos for slides. Not needed to fly (`models/` is enough).

For Claude: with the Google Drive connector, search Drive for `MAE345_data` (or open the link above)
and download it with `download_file_content` if the connector allows a file this size; otherwise ask the
user to download it into the repo root. Don't commit the zip or the unzipped frames (`.gitignore`).

## Staff demos (`il_dataset/`)

38 staff demos, 1.2 GB, needed only to train or replay: download link in `README.md`. Unzip so that
`il_dataset/trial_01 ... trial_38` sit directly in the repo root (watch for `il_dataset/il_dataset/`).
