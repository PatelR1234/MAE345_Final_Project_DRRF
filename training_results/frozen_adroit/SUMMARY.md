# Frozen backbones on Adroit (Dec 15 2026): DINOv2 / Depth Anything V2 vs r12

**Result: neither beats r12, and both are too slow on CPU. r12 stays the pick; these models were not copied back or flown.**

Code: `ai_outputs/frozen/` (`train_policy.py`, `evaluate_policies.py`, `hil_dry_run.py`, `fly_policy.py`, shared
`frozen_model.py` + `augment.py`; Adroit scripts in `ai_outputs/frozen/adroit/`). Full benchmark: `report.md` here
(copied from Adroit `results/bench/report.md`). Checkpoints stay on Adroit:
`/scratch/network/rp1080/mae345-il/checkpoints/frozen__*_b21t3_s*.pt`.

## Setup
- Backbones, frozen: DINOv2 ViT-S/14 (`torch.hub`, pinned to the last commit that runs on python 3.9) and
  Depth-Anything-V2-Small-hf (its encoder's last-layer patch tokens + its predicted relative depth as one extra
  channel). 144x256 input zero-padded to 154x266 (11x19 patches); tokens averaged into the same 3x4 grid as
  SpatialPool; trained part = 1x1 conv (64 ch) + MLP head (~60k params).
- Data: r12's mix `train_data/b21t3` (51,932 samples, 35,444 unique images), all trials (train-all). Loss as r12
  (CE, label smoothing 0.2, sqrt class weights, hover weight 0). 30 epochs, AdamW lr 1e-3, 4 seeds per backbone.
- Augmentation: backbone features cached once per image for 6 views (clean, mirrored, 2 x augmented + mirrored
  augmented: affine, gamma / brightness / contrast / white balance / lighting gradient, hue + channel swap +
  grayscale, blur, 5.8 GHz analog static). Each epoch samples one view per frame.
- Adroit: 2 array tasks (one per backbone) on adroit-h11g2 / h11g3, 1 GPU, 4 CPUs, 16 GB, under 20 min each;
  benchmark job after both. Bundle of code + logs + the 129 source demo folders = 4.0 GB.
- Benchmark: `ai_outputs/frozen/evaluate_policies.py` on held-out own (8 19 30 41), other team, third room, expert
  sets; clean + dark / bright / hue / chswap / static; net = same-way - wrong-way turns with flight settings
  (mask + EMA 0.7). Reference: `models/r12__scr_b21t3_e12_s3.pt` (held-out r12 seed, same data).

## Results (mean over the 4 sets)

| | DINOv2 (4 seeds) | Depth Anything V2 (4 seeds) | r12 s3 |
|---|---|---|---|
| mean all 6 conditions | 53.4 (52.7-54.5) | 53.2 (51.0-54.4) | **57.3** |
| clean | 55.7 | 55.8 | 57.7 |
| worst drop vs clean | -4.1 to -8.6 | -7.9 to -12.4 | **-2.8** |
| static | 46.6-51.0 | 43.0-48.0 | **54.9** |
| other team, clean net | 43.6-51.8 | 55.5-61.8 | **69.0** |
| own held-out, clean net | 58.1-62.6 | 57.9-59.0 | 57.7 |
| expert, clean net | 52.1-57.9 | 45.5-57.9 | 48.8 |
| CPU ms / frame, Adroit (Zenbook) | 64 (39) | 84 (60) | 9 (8) |

## Conclusions
- **Less robust, not more.** The point of a frozen self-supervised backbone was colour / lighting robustness; it is the
  opposite: static, over-exposure and red/blue swap hurt both far more than r12 (which trains end to end with
  `--aug both` resampled every epoch; the frozen heads only saw 6 fixed views per image).
- **Worst on the other team's demos**, the set that predicted the Dec 12 flights (r6). DINOv2 is 17-25 below r12 there.
  Better on our own held-out and expert demos: the same "fits our rooms" pattern as r13's bigger backbones.
- **Over the 50 ms budget** on CPU (20 Hz loop); would only fly with MPS on the Mac, unmeasured.
- Not worth pursuing before demo day. If revisited: fine-tune the last ViT blocks with online augmentation
  (no caching), which costs ~1 h of GPU per run and still leaves the latency problem.
