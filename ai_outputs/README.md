# AI-written policy code: train, evaluate, fly

Written with Claude. They import `dataloader.py` from the repo root, and default to `il_dataset/`, `checkpoints/`, `eval_videos/` and `flight_logs/` in the repo root, so they work from any folder. The commands below are run from the repo root.

| File | What it does |
| --- | --- |
| `policy_model.py` | The network, shared by the other three so training and flight can't drift apart |
| `train.py` | Trains on `il_dataset/`, saves `checkpoints/<name>.pt` (weights + data stats + config) |
| `evaluate.py` | Replays validation demos through the policy offline: accuracy + overlay videos |
| `fly_policy.py` | Flies the policy (or `--dry-run`: camera + model only, no drone) |
| `evaluate_policies.py` | Demo-day benchmark of many checkpoints on the same held-out frames (own + other team's, `--val-split DIR` = the dataloader's val trials): loss, accuracy, per-class P/R + confusion, turn recall / same-way / wrong-way (straight-flight collapse), predicted vs pilot action mix, jitter, the same after the flight mask + EMA, under lighting / recolour / static / analog scanline perturbations, CPU latency. Marks checkpoints that trained on a set as SEEN. -> `training_results/benchmark/<time>/` |
| `hil_dry_run.py` | Hand-held check with the receiver (motors never armed): live annotated preview (command, probabilities, latency, the network's input, HOLD on static), saves `preview.mp4` + `steps.csv` + `summary.json` to `eval_videos/hil/`. `--source DIR\|video` replays recorded frames without hardware |
| `fly_options_offline.py` | Offline tests of `fly_policy.py --stall-land` (replays logged flight positions) and `--hysteresis` (flips + pilot agreement on held-out / flight frames) |
| `flight_summary.py` | One table of every recorded flight (`flight_logs/FLIGHTS.md`, `flights.csv`) + your notes |
| `run_through.py` | Guided camera check -> dry run -> test flight -> full-course flights |
| `merge_demos.py` | Builds `train_data/<name>`: staff + own demos (own trial N -> 100+N, repeats 200+N...), mid-flight idle / backward dropped, own 8 19 30 41 held out to `train_data/heldout` |
| `score_heldout.py` | Scores checkpoints on the held-out own demos through the flight path; `steer_final` = steering onto the box on the final straight |
| `replay_flights.py` | Replays the recorded flights (frames from the zip) through checkpoints: on the final straight of each miss, % of frames steering toward / away from the box |
| `training_queue.py` | Unattended overnight queue per machine (`--machine m3mac` / `asuszenbook`): train, score, rank, more seeds, best -> `models/`. Plans: `TRAINING_PLAN_m3mac.md`, `TRAINING_PLAN_asuszenbook.md` |

## Quick start

```
python dataloader.py                                   # data check (once)
python ai_outputs/train.py --name r18                             # ResNet-18 classifier, 20 epochs
python ai_outputs/evaluate.py --ckpt checkpoints/r18.pt --video   # eval_videos/trial_XX.mp4: green = pilot, red = policy
python ai_outputs/evaluate_policies.py models/r3__*.pt models/r6__*.pt            # benchmark table, clean + perturbed
python ai_outputs/hil_dry_run.py --checkpoint models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt --camera 0 --duration 60   # walk it through the course, live preview
python ai_outputs/fly_policy.py --ckpt checkpoints/r18.pt --camera 1 --dry-run     # hold the drone, walk it through the course
python ai_outputs/fly_policy.py --ckpt checkpoints/r18.pt --camera 1 --group 7 --record
python analyze_il_data.py flight_logs/run_...          # video + plots of the policy's flight
```

## Design choices (and the flags to change them)

- **The network keeps spatial layout.** The standard backbones end in global average pooling, which throws away *where* an obstacle is, and left/right is the whole decision. Here the backbone's feature map goes through a 1x1 conv and is pooled into a 3x4 grid before the head. Tested on synthetic demos, the global-pool version stayed at chance and this one learned.
- **Backbone:** `--arch resnet18` (ImageNet-pretrained, default), `mobilenet_v3_small` (about half the latency), `small_cnn` (from scratch). All fit within the 50 ms budget at 20 Hz.
- **Classification over the action set** (default), with label smoothing and `sqrt` class weights against the dominance of "forward". `--mode regress` for regression. Both report the same "accuracy over the action set", so you can compare them on one slide.
- **Lighting / colour robustness for demo day.** On top of the loader's augmentation, training randomly changes gamma, brightness and white balance, permutes RGB channels, applies grayscale and adds noise (`strong_photometric_aug`). Training only, so flight-time preprocessing is unchanged. `--no-extra-aug` turns it off for an ablation.
- **Checkpoint selection:** the epoch with the best validation balanced accuracy (`--select`). History goes in `checkpoints/<name>_history.json`.
- **State input:** image only by default. `--state-keys vy,roll` (etc.) also feeds state. Avoid `x`/`y`: they describe the layout of the training courses, not the one in front of the drone.

## In flight

- Takeoff, 3 s hover, then the policy runs, matching how the demos were recorded.
- **Action mask:** by default only forward / sideways / diagonal commands can be chosen. Climb, yaw, backward and hover are masked out, so the drone can't stall in front of a pole. `--allow hover,yaw,...` unmasks them.
- `--smooth 0.3`: EMA over the class probabilities, to damp flicker between neighbouring actions.
- **Landing:** after `--land-distance` metres forward (default: the demos' mean, from `il_dataset/`), or `--max-time`, or `l` / Ctrl-C (land), or `esc` (cut motors).
- The camera is read in a background thread and only the newest frame is used. If the video drops out **or turns to receiver static** (`frame_is_static`) for more than 0.5 s the drone holds position, and after 2 s it lands.
- **Safety checks** (added after the first real flights, Dec 10 2026): the estimator wait gives up after 30 s (never takes off late, unattended); arming is confirmed from `supervisor.info` (one retry, else abort); after takeoff + hover the height must be > 0.3 m or the policy never starts; no telemetry for 1 s = radio link lost -> stop (the drone's watchdog cuts the motors).
- Battery voltage is printed before takeoff (warns < 3.7 V) and logged every step.
- **Optional, off by default (Dec 13):** `--stall-land 2.8` lands where it is when forward progress past 2.8 m stalls
  (< `--stall-dx` 0.05 m in `--stall-time` 3 s): stops dithering over the box. `--hysteresis 0.1`: while moving sideways,
  a switch to the other side needs a probability margin > 0.1 over the best same-side / forward action, against
  left/right flip-flopping. Forward and same-side moves are never blocked (unlike `--commit`). Offline tests:
  `python ai_outputs/fly_options_offline.py stall|hyst` -> `training_results/fly_options/SUMMARY.md`.

## Flight log

```
python ai_outputs/fly_policy.py --ckpt models/mnv3_all.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record
python ai_outputs/flight_summary.py --last --result "GOAL" --miss "" --note "what you saw"   # annotate the newest run
python ai_outputs/flight_summary.py                                                         # rebuild the table
```

Each `flight_logs/run_*/metadata.json` holds the flight's settings and why it stopped; `data_log.json` the state/action per step. The raw frames (`images/`) are not in git (330 MB for 17 runs); `trajectory.mp4` is.
