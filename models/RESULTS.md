# Training results

## Summary (paired by train/val split, replay on held-out trials)

| comparison | splits | same-side change | exact change | verdict |
|---|---|---|---|---|
| regression vs classification | 0, 1, 2, 3* | **+2.8 pts** (+1.9, +1.4, +4.3, +3.5) | +2.8 pts | regression better every split |
| label shift +3 vs none | 0-4 | +0.2 (+1.2, +1.2, -2.0, +0.6, +0.1) | +0.3 | no real effect |
| no extra aug vs extra aug | 0, 1 | +0.1 (-1.1, +1.3) | -0.4 | neutral here (val has no lighting change) |
| resnet18 / small_cnn vs mobilenet | 0 | -4.0 / -3.6 | -3.4 / -3.7 | worse (r18 also too slow, 50 ms) |
| `--smooth` 0.5-0.7 vs 0 | 0 | +0.6 | +0.6-0.9 | small free gain |

- Balanced accuracy swings 0.39-0.57 with the split alone; same-steering-side is stable (classify 67.6-68.7% over 5 splits), so compare models on it.
- Final models (all 38 trials, no held-out numbers): `mnv3_all.pt` (classify, 7 ep) and `mnv3_all_regress.pt` (regress, 9 ep).
- Every model plateaus near 64% exact; ~12 pts of the misses are timing within +-0.3 s (`shift_analysis.txt`). More / more consistent demos is the remaining lever.

*Split 3 regression run was stopped at epoch 7 (external Ctrl+C at 21:46); scored with its best saved epoch (5).

## All runs

Val = held-out trials. Seed 0 (default) val trials: 1,13,14,23,24,29,36,38; `_seed1`/`_seed2` runs use other splits, so compare them only with runs of the same seed. Replay = evaluate.py on the val trials (shifted models scored on the ORIGINAL labels; regression snapped to the nearest action).

| run | what | best epoch | val balanced acc | val acc | replay exact | replay same side |
|---|---|---|---|---|---|---|
| `mnv3_all` | FINAL: all 38 trials, last epoch (val NOT held out) | 7 | 0.762 | 0.849 | - | - |
| `mnv3` | baseline: mobilenet classify, defaults | 6 | 0.445 | 0.638 | 63.8% | 68.2% |
| `mnv3_noaug` | no extra lighting/colour aug | 5 | 0.427 | 0.620 | 62.0% | 67.1% |
| `mnv3_noaug_seed1` | no extra aug, split seed 1 | 4 | 0.427 | 0.626 | 62.6% | 69.6% |
| `mnv3_reg` | stronger regularization | 5 | 0.367 | 0.625 | 62.5% | 66.7% |
| `mnv3_reg_inv` | stronger reg + inverse class weights | 5 | 0.295 | 0.068 | 6.8% | 66.9% |
| `mnv3_regress` | regression | 3 | 0.306 | 0.657 | 65.7% | 70.1% |
| `mnv3_regress_seed1` | regression, split seed 1 | 8 | 0.309 | 0.638 | 63.8% | 69.7% |
| `mnv3_regress_seed2` | regression, split seed 2 | 9 | 0.352 | 0.661 | 66.1% | 71.9% |
| `mnv3_regress_seed3` | regression, split seed 3 (stopped at epoch 7) | 5 | 0.442 | 0.643 | 64.3% | 71.7% |
| `mnv3_seed1` | baseline, split seed 1 | 2 | 0.393 | 0.616 | 61.6% | 68.3% |
| `mnv3_seed2` | baseline, split seed 2 | 6 | 0.423 | 0.591 | 59.1% | 67.6% |
| `mnv3_seed3` | baseline, split seed 3 | 6 | 0.570 | 0.643 | 64.3% | 68.2% |
| `mnv3_seed4` | baseline, split seed 4 | 7 | 0.471 | 0.636 | 63.6% | 68.7% |
| `mnv3_shift3` | labels shifted +3 frames | 5 | 0.422 | 0.641 | 64.4% | 69.4% |
| `mnv3_shift3_seed1` | shift +3, split seed 1 | 7 | 0.443 | 0.652 | 63.8% | 69.5% |
| `mnv3_shift3_seed2` | shift +3, split seed 2 | 7 | 0.405 | 0.579 | 57.0% | 65.6% |
| `mnv3_shift3_seed3` | shift +3, split seed 3 | 6 | 0.586 | 0.669 | 65.2% | 68.8% |
| `mnv3_shift3_seed4` | shift +3, split seed 4 | 7 | 0.462 | 0.637 | 63.5% | 68.8% |
| `mnv3_shift6` | labels shifted +6 frames | 7 | 0.394 | 0.638 | 63.6% | 68.9% |
| `r18` | resnet18 (50 ms/frame: too slow) | 3 | 0.425 | 0.604 | 60.4% | 64.2% |
| `small_cnn` | small CNN from scratch | 15 | 0.376 | 0.601 | 60.1% | 64.6% |

## mnv3 smoothing (`--smooth`), flight action mask

| smooth | exact | same side |
|---|---|---|
| 0 | 64.1% | 68.5% |
| 0.3 | 64.6% | 68.9% |
| 0.5 | 64.7% | 69.1% |
| 0.7 | 65.0% | 69.1% |
| 0.85 | 64.6% | 68.5% |

Reaction-delay analysis: `shift_analysis.txt`. Logs: `overnight2.log`, `overnight4.log`.