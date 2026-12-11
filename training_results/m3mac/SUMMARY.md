# Training results: m3mac

Updated 2026-12-11 03:03, 3.5 h into the queue. Scores on held-out own demos 8 19 30 41 (`score_heldout.py`, flight path, smooth 0.7). score = (side + steer_final) / 2; steer_final = on the final straight, how often the policy steers the way the pilot did when the pilot steered.

Baseline `models/mnv3_all.pt`: side 61.3, poles 70.0, steer_final 31.5, score 46.4.

## Recipes (mean over seeds)

| recipe | runs | score | side | poles | steer_final | eligible |
|---|---|---|---|---|---|---|
| ft_comb1_e6 | 23 | 71.9 | 71.2 | 68.2 | 72.6 | yes |
| ft_own_e4 | 3 | 70.8 | 70.2 | 68.0 | 71.3 | yes |
| ft_own_e2 | 3 | 70.8 | 70.1 | 68.5 | 71.4 | yes |
| ft_comb1_e3 | 13 | 70.6 | 70.4 | 68.7 | 70.9 | yes |
| scratch_comb1_e7 | 3 | 75.7 | 70.3 | 62.5 | 81.1 | no (poles) |
| ft_comb3_e3 | 3 | 73.1 | 70.3 | 65.4 | 75.9 | no (poles) |
| ft_own_e8 | 3 | 70.3 | 69.1 | 64.8 | 71.4 | no (poles) |

## Best runs

| run | score | side | poles | steer_final |
|---|---|---|---|---|
| scratch_comb1_e7_s2 | 75.85 | 68.8 | 60.2 | 82.9 |
| scratch_comb1_e7_s0 | 75.8 | 72.1 | 65.0 | 79.5 |
| scratch_comb1_e7_s1 | 75.4 | 70.0 | 62.3 | 80.8 |
| ft_comb3_e3_s1 | 74.3 | 70.9 | 65.6 | 77.7 |
| ft_comb1_e3_s12 | 73.25 | 71.2 | 68.7 | 75.3 |
| ft_comb1_e6_s11 | 73.2 | 71.1 | 67.5 | 75.3 |
| ft_comb1_e6_s29 | 73.15 | 71.3 | 67.8 | 75.0 |
| ft_comb1_e6_s32 | 73.1 | 71.2 | 68.1 | 75.0 |
| ft_comb1_e6_s1 | 72.9 | 71.8 | 68.7 | 74.0 |
| ft_comb1_e6_s31 | 72.85 | 71.7 | 67.8 | 74.0 |

## All-data finals (best recipe retrained with the held-out demos too)

Held-out scores below are NOT fair (these models trained on those demos); only flights compare them.

- ft_comb1_e6_alldata_s20: score 81.55, steer_final 84.2
- ft_comb1_e6_alldata_s21: score 79.0, steer_final 80.5

## Copied to models/ (fly these)

- `models/m3mac__ft_comb1_e3_s12.pt`
- `models/m3mac__ft_comb1_e6_s11.pt`
- `models/m3mac__ft_comb1_e6_s29.pt`
- `models/m3mac__ft_comb1_e6_alldata_s20.pt`
- `models/m3mac__ft_comb1_e6_alldata_s21.pt`

## Added after the queue (Dec 11, 03:05-03:40)
The queue ended at 3.5 h: phase 2 ran out of seeds (30), not time (cap now 190). With the spare time:

**All-data from-scratch models** (`scratch_comb1_e7` on staff + all own demos, seeds 20, 21): held-out score 88.2 / 88.0
(not fair: trained on the held-out demos). `models/m3mac__scratch_comb1_e7_alldata_s20.pt` copied as a second model family.

**Replay of today's real flights** (`python ai_outputs/replay_flights.py ...`): frames of the 5 misses with a known side
(left x3, right x2), final straight x >= 1.6 m, flight mask, smooth 0.7. Open loop: shows whether the model would
start steering onto the box, not where it would land.

| model | toward box | away | per miss (toward %) | steer on the 2 goal runs |
|---|---|---|---|---|
| `mnv3_all.pt` (flown today) | 9.5% | 0% | 20 0 23 3 0 | 78% |
| ft_comb1_e6_alldata_s21 | **92.2%** | 0% | 95 91 100 93 82 | 83% |
| ft_comb1_e6_s11 | 91.4% | 0% | 94 95 100 86 82 | 84% |
| ft_comb1_e6_alldata_s20 | 90.8% | 0% | 93 92 100 92 76 | 84% |
| ft_comb1_e6_s29 | 89.7% | 0% | 94 89 100 87 77 | 85% |
| scratch_comb1_e7_alldata_s20 | 89.7% | 0% | 93 99 93 78 85 | 85% |
| ft_comb1_e3_s12 | 87.4% | 0% | 92 89 100 79 76 | 85% |
| scratch_comb1_e7_alldata_s21 | 86.3% | 0% | 86 78 93 87 86 | 85% |
| ft_own_e2_s0 | 85.1% | 0% | 80 87 98 78 84 | 83% |
| ft_comb3_e3_s1 (poles -4.4, not eligible) | 94.5% | 0% | 95 100 100 95 83 | 85% |
| scratch_comb1_e7_s0 (poles -5, not eligible) | 79.0% | 0% | 93 92 100 59 49 | 84% |

Every new model steers toward the box on most final-straight frames of the misses and never away; mnv3_all flew
straight. Same architecture as mnv3_all (mobilenet_v3_small, 144x256), so flight latency is unchanged.

**Fly in this order** (two model families, so one bad trait doesn't sink all three):
1. `models/m3mac__ft_comb1_e6_alldata_s21.pt`: fine-tune of mnv3_all on staff + all own demos (best replay).
2. `models/m3mac__ft_comb1_e6_s11.pt`: same recipe with held-out demos out (best fair held-out score among eligible runs).
3. `models/m3mac__scratch_comb1_e7_alldata_s20.pt`: from ImageNet on staff + all own demos (different family).
Fallback: `models/mnv3_all.pt`. Watch for overshoot: they steer a lot more on the final straight (diagonals at 0.2 m/s).
