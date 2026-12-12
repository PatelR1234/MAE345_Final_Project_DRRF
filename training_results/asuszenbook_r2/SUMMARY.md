# Training results: asuszenbook_r2

Updated 2026-12-11 19:15, 4.0 h into the queue. Scores on held-out own demos 8 19 30 41 (`score_heldout.py`, flight path, smooth 0.7). score = (side + steer_final) / 2; steer_final = on the final straight, how often the policy steers the way the pilot did when the pilot steered.

Baseline `models/mnv3_all.pt`: side 61.3, poles 70.0, steer_final 31.2, score 46.25.

## Recipes (mean over seeds)

| recipe | runs | score | side | poles | steer_final | eligible |
|---|---|---|---|---|---|---|
| ft_comb2_e3 | 16 | 71.9 | 70.9 | 67.6 | 72.9 | yes |
| ft_comb3_e3_lr5e-5 | 31 | 71.6 | 70.3 | 67.3 | 72.9 | yes |
| ft_comb1_e10 | 3 | 72.7 | 71.1 | 66.9 | 74.3 | no (poles) |
| ft_comb2_e6 | 3 | 72.4 | 70.1 | 65.2 | 74.7 | no (poles) |

## Best runs

| run | score | side | poles | steer_final |
|---|---|---|---|---|
| ft_comb1_e10_s1 | 73.35 | 72.0 | 67.8 | 74.7 |
| ft_comb1_e10_s0 | 73.2 | 71.1 | 66.9 | 75.3 |
| ft_comb2_e6_s0 | 73.15 | 69.9 | 64.1 | 76.4 |
| ft_comb3_e3_lr5e-5_s1 | 72.95 | 70.6 | 67.2 | 75.3 |
| ft_comb3_e3_lr5e-5_s47 | 72.9 | 69.8 | 65.4 | 76.0 |
| ft_comb2_e3_s30 | 72.8 | 71.3 | 67.4 | 74.3 |
| ft_comb3_e3_lr5e-5_s34 | 72.75 | 71.5 | 68.7 | 74.0 |
| ft_comb2_e3_s48 | 72.7 | 71.1 | 68.1 | 74.3 |
| ft_comb2_e3_s21 | 72.7 | 71.1 | 68.2 | 74.3 |
| ft_comb2_e3_s27 | 72.6 | 71.2 | 68.5 | 74.0 |

## All-data finals (best recipe retrained with the held-out demos too)

Held-out scores below are NOT fair (these models trained on those demos); only flights compare them.

- ft_comb3_e3_lr5e-5_alldata_s20: score 79.45, steer_final 82.9
- ft_comb3_e3_lr5e-5_alldata_s21: score 80.15, steer_final 82.9

## Copied to models/ (fly these)

- `models/asuszenbook_r2__ft_comb1_e10_s1.pt`
- `models/asuszenbook_r2__ft_comb3_e3_lr5e-5_s1.pt`
- `models/asuszenbook_r2__ft_comb2_e3_s30.pt`
- `models/asuszenbook_r2__ft_comb3_e3_lr5e-5_alldata_s20.pt`
- `models/asuszenbook_r2__ft_comb3_e3_lr5e-5_alldata_s21.pt`
