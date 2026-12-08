# AI-written policy code: train, evaluate, fly

Written with Claude. They import `dataloader.py` from the repo root, and default to `il_dataset/`, `checkpoints/`, `eval_videos/` and `flight_logs/` in the repo root, so they work from any folder. The commands below are run from the repo root.

| File | What it does |
| --- | --- |
| `policy_model.py` | The network, shared by the other three so training and flight can't drift apart |
| `train.py` | Trains on `il_dataset/`, saves `checkpoints/<name>.pt` (weights + data stats + config) |
| `evaluate.py` | Replays validation demos through the policy offline: accuracy + overlay videos |
| `fly_policy.py` | Flies the policy (or `--dry-run`: camera + model only, no drone) |

## Quick start

```
python dataloader.py                                   # data check (once)
python ai_outputs/train.py --name r18                             # ResNet-18 classifier, 20 epochs
python ai_outputs/evaluate.py --ckpt checkpoints/r18.pt --video   # eval_videos/trial_XX.mp4: green = pilot, red = policy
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
- The camera is read in a background thread and only the newest frame is used. If the video drops out for more than 0.5 s the drone holds position, and after 2 s it lands.
