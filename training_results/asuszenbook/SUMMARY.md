# Training results: asuszenbook

Updated 2026-12-11 14:51, 5.1 h into the queue. Scores on held-out own demos 8 19 30 41 (`score_heldout.py`, flight path, smooth 0.7). score = (side + steer_final) / 2; steer_final = on the final straight, how often the policy steers the way the pilot did when the pilot steered.

Baseline `models/mnv3_all.pt`: side 61.3, poles 70.0, steer_final 31.2, score 46.25.

## Recipes (mean over seeds)

| recipe | runs | score | side | poles | steer_final | eligible |
|---|---|---|---|---|---|---|
| scratch_comb1_e7 | 13 | 75.2 | 69.8 | 62.0 | 80.6 | no (poles) |
| scratch_comb1_e12 | 22 | 74.7 | 68.7 | 60.0 | 80.8 | no (poles) |
| scratch_comb3_e7 | 3 | 74.7 | 68.1 | 59.3 | 81.3 | no (poles) |
| ft_comb3_e3 | 3 | 72.7 | 69.9 | 65.3 | 75.4 | no (poles) |
| scratch_comb5_e7 | 3 | 72.6 | 67.2 | 58.9 | 78.0 | no (poles) |

## Best runs

| run | score | side | poles | steer_final |
|---|---|---|---|---|
| scratch_comb1_e7_s12 | 77.75 | 72.3 | 66.3 | 83.2 |
| scratch_comb3_e7_s1 | 77.4 | 69.9 | 61.9 | 84.9 |
| scratch_comb1_e12_s22 | 76.7 | 70.9 | 63.2 | 82.5 |
| scratch_comb1_e12_s23 | 76.6 | 71.4 | 64.4 | 81.8 |
| scratch_comb1_e12_s37 | 76.5 | 70.5 | 62.6 | 82.5 |
| scratch_comb1_e7_s21 | 76.4 | 71.6 | 64.1 | 81.2 |
| scratch_comb1_e7_s15 | 76.15 | 69.1 | 59.9 | 83.2 |
| scratch_comb1_e7_s2 | 75.8 | 71.1 | 64.5 | 80.5 |
| scratch_comb1_e12_s38 | 75.75 | 70.0 | 62.2 | 81.5 |
| scratch_comb1_e12_s25 | 75.75 | 69.3 | 60.1 | 82.2 |
