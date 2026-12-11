# Retraining with our own demos (overnight Dec 10-11 2026)

Data: 38 staff demos + 41 own demos (own trial N = trial_{100+N} in the merged folders, built by
`ai_outputs/build_combined.py`: own mid-flight hovers and backward steps dropped). All classify,
mobilenet_v3_small, same settings as `mnv3_all.pt`. Scored by `ai_outputs/score_folds.py` on held-out
own demos (fold A = own [4, 9, 14, 19, 24, 29, 34, 39], fold B = own [6, 11, 16, 21, 26, 31, 36, 41]), frames in order, `--smooth 0.7`,
flight action mask. steer_recall = of the frames where the pilot steered, share where the policy steered
the same side (the Dec 10 failure: it flew straight past the box). final_* = from 1.6 m forward.

| model | fold | same_side | steer_recall | final_steer_recall | fwd_recall | exact | best epoch |
|---|---|---|---|---|---|---|---|
| mnv3_all.pt (current, staff only) | A | 0.6917 | 0.2202 | 0.2647 | 0.9118 | 0.6736 | |
| mnv3_all.pt (current, staff only) | B | 0.6627 | 0.2308 | 0.2324 | 0.9254 | 0.6142 | |
| comb (comb) | A | 0.7003 | 0.6747 | 0.6604 | 0.7122 | 0.6605 | 5 |
| own (own) | A | 0.6632 | 0.7401 | 0.7406 | 0.6273 | 0.6266 | 3 |
| x2 (comb_x2) | A | 0.7107 | 0.5966 | 0.5775 | 0.7639 | 0.6713 | 3 |
| comb (comb) | B | 0.7846 | 0.6031 | 0.6971 | 0.8949 | 0.7698 | 5 |
| own (own) | B | 0.7736 | 0.6511 | 0.7235 | 0.8481 | 0.7563 | 10 |
| x2 (comb_x2) | B | 0.7685 | 0.5886 | 0.6588 | 0.878 | 0.7475 | 4 |

Config score (mean of same_side and steer_recall over both folds): comb 0.691, x2 0.666, own 0.707
Final models (both trained on every trial of their data, `--train-all`):
- `models/mnv3_combined.pt` = comb (staff + own), 5 epochs (best epoch on both folds). This laptop's pick.
  Best same_side on both folds, steer_recall ~3x the current model (0.60-0.67 vs 0.22-0.23), still flies
  straight when the pilot did (fwd_recall 0.71 / 0.89), and keeps the staff data's variety for the
  lighting / colour flights.
- `models/mnv3_own.pt` = own demos only, 6 epochs. The queue's automatic pick (its score, the mean of
  same_side and steer_recall, put it 0.016 ahead of comb: within the fold-to-fold noise). Steers the most
  (steer_recall 0.74 / 0.65) but also when the pilot flew straight (fwd_recall 0.63 on fold A): fallback if
  comb still drifts past the box.
- x2 (own demos counted twice) was no better than comb; not trained as a final model.

Fly like mnv3_all.pt: `--ckpt models/mnv3_combined.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --record`.
Then A/B against `mnv3_all.pt` on the same start spots (`ai_outputs/DATA_COLLECTION_PLAN.md` step 5).
Queue log: `checkpoints/own_queue.log` (6.5 h; comb final trained afterwards by hand, ~1 h).

## Replay of the real misses (added Dec 11, `ai_outputs/replay_flights.py`, fair for every model: no flight frames in training)

| model | toward box on missed flights' final straight | steering on goal flights |
|---|---|---|
| mnv3_all.pt | 9.5% | 78% |
| mnv3_combined.pt | 91.6% | 87% |
| mnv3_own.pt | 96.0% | 85% |
| m3mac__ft_comb1_e6_alldata_s21.pt (Mac pick 1) | 92.2% | 83% |
| m3mac__ft_comb1_e6_s11.pt (Mac pick 2) | 91.4% | 84% |
| m3mac__scratch_comb1_e7_alldata_s20.pt (Mac pick 3) | 89.7% | 85% |

The Mac (55 runs, `training_results/m3mac/`) and this laptop agree; the staff + own models are within noise of each
other, so fly the Mac picks first and keep these as a replicate. Open loop: it says they start steering onto the box,
not where they land; watch for overshoot.
