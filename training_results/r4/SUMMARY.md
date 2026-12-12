# Robustness rounds (r4): Zenbook, Dec 12 2026

Ranked by total = (clean + robust + unseen) / 3; unseen = mean score under 6 corruptions no training augmentation produces (jpeg, pixelate, flare, stripes, tint, fog; `ai_outputs/unseen_corrupt.py`). r3 reference runs were rescored on them (`refs.csv`).

Updated 2026-12-12 14:44. Held-out own demos 8 19 30 41, flight path (mask, smooth 0.7). clean = score on the held-out demos as recorded; robust = mean score under 7 fixed corruptions (dark, bright, lowcontrast, recolor, warm_shadow, blur_static, distort; `ai_outputs/robust_aug.py`); combined = (clean + robust) / 2. Eligible = mean clean pole agreement >= 67.0 (mnv3_all - 3.0) and mean robust pole agreement >= 65.1 (mnv3_all - 5.0).

Baseline `mnv3_all.pt`: clean 46.25 (poles 70.0, steer_final 31.2), robust 49.63 (poles 70.11), combined 47.94, unseen 49.13 (poles 65.9), total 48.34; dark 49.25, bright 52.6, lowcontrast 52.45, recolor 43.5, warm_shadow 47.25, blur_static 55.35, distort 47.0

## Recipes (mean over seeds)

| recipe | runs | total | unseen | unseen poles | combined | clean | robust | poles | robust poles | steer_final | robust steer | eligible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ft_comb1_e9_rob2_cons | 10 | 74.2 | 72.6 | 66.0 | 75.0 | 75.1 | 75.0 | 69.5 | 66.4 | 77.6 | 78.8 | yes |
| ft_comb1_e9_rob_ls2 | 3 | 74.1 | 72.6 | 62.3 | 74.9 | 75.2 | 74.5 | 69.5 | 65.5 | 77.9 | 78.7 | yes |
| ft_comb1_e9_rob2_kdr3 | 5 | 73.8 | 72.4 | 67.1 | 74.6 | 74.7 | 74.4 | 70.5 | 67.6 | 76.6 | 77.6 | yes |
| ft_comb1_e9_rob2_ls2 | 2 | 73.8 | 72.1 | 64.7 | 74.6 | 74.9 | 74.3 | 69.0 | 65.8 | 77.9 | 78.6 | yes |
| ft_comb2_e9_rob2_kd03 | 2 | 72.5 | 71.3 | 67.4 | 73.1 | 73.2 | 73.1 | 68.6 | 65.9 | 74.7 | 75.8 | yes |
| ft_comb1_e6_base | 3 | 71.8 | 70.6 | 61.9 | 72.5 | 72.3 | 72.6 | 68.6 | 65.3 | 73.3 | 75.4 | yes |
| ft_comb1_e9_rob2_kd03 | 1 | 71.1 | 70.5 | 66.9 | 71.4 | 71.0 | 71.8 | 68.4 | 67.5 | 71.9 | 73.5 | yes |
| ft_comb2_e9_rob2_kd1 | 1 | 68.1 | 65.9 | 68.4 | 69.2 | 69.4 | 69.1 | 68.7 | 67.5 | 68.2 | 68.4 | yes |
| ft_comb1_e9_rob_kd1 | 1 | 67.9 | 66.1 | 64.3 | 68.8 | 68.8 | 68.7 | 68.7 | 68.4 | 67.5 | 67.5 | yes |
| ft_comb1_e9_rob2_kd1 | 1 | 67.0 | 64.4 | 69.7 | 68.3 | 69.0 | 67.7 | 72.7 | 69.4 | 66.4 | 65.4 | yes |

## Best runs

| run | total | clean | robust | poles | robust poles | dark | bright | lowcontrast | recolor | warm_shadow | blur_static | distort | u_jpeg | u_pixelate | u_flare | u_stripes | u_tint | u_fog |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ft_comb1_e9_rob2_cons_s13 | 75.08 | 76.6 | 75.67 | 70.5 | 67.44 | 76.25 | 76.4 | 77.25 | 76.0 | 73.85 | 77.1 | 72.85 | 71.2 | 76.55 | 76.05 | 60.05 | 76.85 | 77.05 |
| ft_comb1_e9_rob2_cons_s10 | 74.71 | 75.65 | 75.5 | 70.2 | 66.87 | 76.45 | 75.1 | 77.2 | 75.05 | 73.85 | 76.6 | 74.25 | 71.0 | 77.5 | 75.25 | 60.2 | 76.15 | 77.75 |
| ft_comb1_e9_rob2_cons_s19 | 74.65 | 75.85 | 75.29 | 70.2 | 66.66 | 77.1 | 74.15 | 76.8 | 75.0 | 72.65 | 76.45 | 74.85 | 71.9 | 76.9 | 75.25 | 59.95 | 75.9 | 76.9 |
| ft_comb1_e9_rob2_cons_s17 | 74.57 | 75.6 | 75.29 | 69.3 | 66.46 | 76.75 | 75.35 | 76.45 | 74.7 | 73.0 | 76.75 | 74.0 | 71.6 | 77.15 | 75.7 | 60.2 | 75.7 | 76.5 |
| ft_comb1_e9_rob2_kdr3_s18 | 74.37 | 75.7 | 74.83 | 70.6 | 67.6 | 75.05 | 74.45 | 75.75 | 74.2 | 72.6 | 76.95 | 74.8 | 71.55 | 76.5 | 75.3 | 60.45 | 74.55 | 77.05 |
| ft_comb1_e9_rob2_cons_s11 | 74.29 | 74.85 | 74.98 | 70.3 | 66.76 | 76.0 | 73.8 | 76.15 | 74.6 | 73.0 | 77.0 | 74.3 | 71.15 | 76.95 | 74.95 | 63.3 | 75.05 | 76.75 |
| ft_comb1_e9_rob_ls2_s0 | 74.28 | 75.35 | 74.43 | 68.7 | 65.19 | 75.3 | 74.05 | 76.0 | 74.6 | 71.0 | 76.65 | 73.4 | 70.6 | 76.9 | 75.5 | 64.25 | 74.3 | 76.8 |
| ft_comb1_e9_rob2_cons_s0 | 74.2 | 74.9 | 74.91 | 68.7 | 66.1 | 75.8 | 74.55 | 76.45 | 75.1 | 72.6 | 76.55 | 73.35 | 71.7 | 76.5 | 75.3 | 61.1 | 75.75 | 76.35 |
| ft_comb1_e9_rob_ls2_s2 | 74.16 | 75.65 | 74.38 | 70.8 | 65.86 | 75.05 | 74.95 | 75.85 | 73.5 | 71.65 | 76.85 | 72.8 | 70.75 | 75.1 | 74.6 | 63.25 | 73.9 | 77.15 |
| ft_comb1_e9_rob2_kdr3_s0 | 74.02 | 75.1 | 74.52 | 70.5 | 67.53 | 75.5 | 74.25 | 75.55 | 73.45 | 72.7 | 76.8 | 73.4 | 71.4 | 76.6 | 74.7 | 61.25 | 73.9 | 76.75 |
| ft_comb1_e9_rob_ls2_s1 | 73.9 | 74.75 | 74.76 | 69.1 | 65.53 | 76.95 | 74.2 | 75.55 | 74.9 | 71.9 | 76.65 | 73.2 | 70.4 | 76.05 | 74.6 | 61.15 | 74.05 | 76.9 |
| ft_comb1_e9_rob2_ls2_s1 | 73.9 | 75.25 | 74.17 | 69.3 | 65.54 | 75.5 | 73.25 | 74.85 | 74.3 | 71.05 | 77.0 | 73.25 | 71.0 | 76.15 | 74.65 | 62.1 | 73.75 | 75.95 |

All-data finals (trained on the held-out demos too, so their clean score is not fair; the robust score still says something about the corruptions):

- ft_comb1_e9_rob2_cons_alldata_s20: clean 78.75, robust 78.2, unseen 75.34
- ft_comb1_e9_rob2_cons_alldata_s21: clean 78.35, robust 78.57, unseen 75.1

## Copied to models/

- `models/r4__ft_comb1_e9_rob2_cons_s13.pt`
- `models/r4__ft_comb1_e9_rob2_cons_s10.pt`
- `models/r4__ft_comb1_e9_rob2_cons_s19.pt`
- `models/r4__ft_comb1_e9_rob2_cons_alldata_s20.pt`
- `models/r4__ft_comb1_e9_rob2_cons_alldata_s21.pt`
