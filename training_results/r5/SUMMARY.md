# Robustness rounds (r5): Zenbook, Dec 12 2026

Ranked by total = (clean + robust + unseen) / 3; unseen = mean score under 6 corruptions no training augmentation produces (jpeg, pixelate, flare, stripes, tint, fog; `ai_outputs/unseen_corrupt.py`). r3 reference runs were rescored on them (`refs.csv`).

total4 = (clean + robust + unseen + other) / 4; other = score on 6 held-out demos of another team (train_data/heldout_other: trials 5 15 24 40 50 57; same room and goal box, other pole layouts and colours). Earlier models rescored in `refs.csv`.

Updated 2026-12-13 07:59. Held-out own demos 8 19 30 41, flight path (mask, smooth 0.7). clean = score on the held-out demos as recorded; robust = mean score under 7 fixed corruptions (dark, bright, lowcontrast, recolor, warm_shadow, blur_static, distort; `ai_outputs/robust_aug.py`); combined = (clean + robust) / 2. Eligible = mean clean pole agreement >= 67.0 (mnv3_all - 3.0) and mean robust pole agreement >= 65.1 (mnv3_all - 5.0).

Baseline `mnv3_all.pt`: clean 46.25 (poles 70.0, steer_final 31.2), robust 49.63 (poles 70.11), combined 47.94, unseen 49.13 (poles 65.9), total 48.34; dark 49.25, bright 52.6, lowcontrast 52.45, recolor 43.5, warm_shadow 47.25, blur_static 55.35, distort 47.0

## Recipes (mean over seeds)

| recipe | runs | total4 | other | other poles | other steer_final | total | unseen | unseen poles | combined | clean | robust | poles | robust poles | steer_final | robust steer | eligible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ft_comb1_e9_rob2_cons | 3 | 76.0 | 79.6 | 62.9 | 86.4 | 74.8 | 72.9 | 66.3 | 75.8 | 76.0 | 75.5 | 70.3 | 67.0 | 78.6 | 79.3 | yes |
| ft_comb1_e9_rob_ls2 | 1 | 75.7 | 80.3 | 66.1 | 85.9 | 74.2 | 72.5 | 62.1 | 75.0 | 75.7 | 74.4 | 70.8 | 65.9 | 77.7 | 78.3 | yes |
| ftr4_othown2_e4_r2c | 25 | 75.5 | 76.9 | 57.0 | 84.9 | 75.1 | 73.8 | 68.1 | 75.7 | 75.3 | 76.1 | 70.7 | 68.7 | 77.6 | 80.1 | yes |
| ftr4_othown2_e6_r2c | 13 | 75.4 | 76.5 | 56.5 | 84.5 | 75.0 | 73.7 | 68.2 | 75.7 | 75.4 | 76.0 | 69.8 | 68.3 | 78.0 | 80.1 | yes |
| ft_oth1own2_e9_r2c | 8 | 75.4 | 76.1 | 54.8 | 85.2 | 75.1 | 73.5 | 66.8 | 75.9 | 75.7 | 76.0 | 68.2 | 66.9 | 79.4 | 80.7 | yes |
| ftr4_oth1_e6_r2c | 2 | 75.1 | 74.3 | 55.4 | 81.4 | 75.4 | 74.2 | 68.4 | 76.0 | 75.2 | 76.7 | 71.3 | 69.0 | 77.6 | 81.4 | yes |
| ftr4_oth1_e4_lr1e4_r2c | 2 | 75.0 | 73.8 | 55.0 | 80.6 | 75.4 | 74.3 | 68.5 | 75.9 | 75.0 | 76.9 | 70.8 | 69.1 | 77.2 | 81.4 | yes |
| ftr4_oth1_e4_r2c | 5 | 74.8 | 74.0 | 56.1 | 80.7 | 75.0 | 73.8 | 68.2 | 75.6 | 74.9 | 76.3 | 71.3 | 68.8 | 77.3 | 80.7 | yes |
| ft_oth1_e9_r2c | 2 | 74.1 | 72.8 | 54.0 | 80.3 | 74.6 | 73.0 | 67.4 | 75.4 | 74.6 | 76.2 | 69.2 | 67.7 | 77.4 | 81.3 | yes |
| ft_oth1_e6_r2c | 2 | 73.0 | 72.0 | 53.0 | 78.9 | 73.3 | 72.0 | 67.0 | 73.9 | 72.2 | 75.6 | 68.5 | 68.4 | 74.2 | 80.3 | yes |

## Best runs

| run | total4 | clean | robust | poles | robust poles | dark | bright | lowcontrast | recolor | warm_shadow | blur_static | distort | u_jpeg | u_pixelate | u_flare | u_stripes | u_tint | u_fog |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ftr4_othown2_e4_r2c_s17 | 76.49 | 76.15 | 76.71 | 71.2 | 68.94 | 77.45 | 76.75 | 77.1 | 76.7 | 74.55 | 79.15 | 75.3 | 77.75 | 77.2 | 75.6 | 62.05 | 75.95 | 77.8 |
| ft_comb1_e9_rob2_cons_s10 | 76.07 | 75.65 | 75.5 | 70.2 | 66.87 | 76.45 | 75.1 | 77.2 | 75.05 | 73.85 | 76.6 | 74.25 | 71.0 | 77.5 | 75.25 | 60.2 | 76.15 | 77.75 |
| ftr4_othown2_e4_r2c_s26 | 76.06 | 75.8 | 76.22 | 71.4 | 68.56 | 76.95 | 76.8 | 76.8 | 75.95 | 74.15 | 78.0 | 74.9 | 77.25 | 77.6 | 75.0 | 63.65 | 75.6 | 77.2 |
| ft_comb1_e9_rob2_cons_s13 | 76.04 | 76.6 | 75.67 | 70.5 | 67.44 | 76.25 | 76.4 | 77.25 | 76.0 | 73.85 | 77.1 | 72.85 | 71.2 | 76.55 | 76.05 | 60.05 | 76.85 | 77.05 |
| ftr4_othown2_e4_r2c_s20 | 76.0 | 76.95 | 76.27 | 72.1 | 69.93 | 77.2 | 76.7 | 77.1 | 75.25 | 74.95 | 77.55 | 75.15 | 77.8 | 77.65 | 75.65 | 60.45 | 76.05 | 77.6 |
| ftr4_othown2_e4_r2c_s40 | 75.97 | 75.95 | 76.13 | 71.2 | 68.51 | 77.15 | 76.95 | 76.65 | 75.8 | 74.15 | 77.35 | 74.85 | 76.0 | 77.4 | 75.5 | 61.25 | 75.9 | 77.5 |
| ftr4_othown2_e6_r2c_s21 | 75.92 | 76.5 | 76.15 | 70.2 | 68.41 | 76.85 | 76.55 | 76.45 | 75.75 | 75.1 | 77.7 | 74.65 | 78.3 | 77.15 | 75.75 | 58.05 | 76.15 | 77.15 |
| ft_comb1_e9_rob2_cons_s19 | 75.91 | 75.85 | 75.29 | 70.2 | 66.66 | 77.1 | 74.15 | 76.8 | 75.0 | 72.65 | 76.45 | 74.85 | 71.9 | 76.9 | 75.25 | 59.95 | 75.9 | 76.9 |
| ftr4_othown2_e4_r2c_s11 | 75.84 | 75.35 | 76.31 | 70.3 | 68.96 | 77.35 | 76.45 | 77.05 | 75.85 | 74.45 | 77.7 | 75.35 | 77.2 | 76.8 | 74.75 | 59.5 | 75.6 | 77.5 |
| ftr4_othown2_e6_r2c_s18 | 75.82 | 75.7 | 76.66 | 70.0 | 68.64 | 77.2 | 77.15 | 76.55 | 76.1 | 75.2 | 79.05 | 75.35 | 78.3 | 77.8 | 75.35 | 59.35 | 76.4 | 77.55 |
| ftr4_othown2_e4_r2c_s28 | 75.81 | 75.85 | 76.4 | 71.1 | 68.99 | 77.55 | 76.8 | 77.3 | 75.9 | 74.55 | 77.55 | 75.15 | 77.05 | 76.7 | 75.15 | 62.1 | 76.05 | 77.85 |
| ftr4_othown2_e4_r2c_s1 | 75.81 | 76.3 | 76.19 | 71.5 | 68.59 | 77.3 | 76.75 | 76.6 | 75.95 | 74.6 | 77.0 | 75.15 | 77.9 | 76.95 | 75.25 | 61.9 | 75.45 | 77.9 |

All-data finals (trained on the held-out demos too, so their clean score is not fair; the robust score still says something about the corruptions):

- ft_oth1own2_e9_r2c_alldata_s20: clean 84.2, robust 83.91, unseen 80.27
- ft_oth1own2_e9_r2c_alldata_s21: clean 83.8, robust 83.71, unseen 80.08
- ftr4_othown2_e4_r2c_alldata_s20: clean 80.2, robust 80.11, unseen 76.69
- ftr4_othown2_e4_r2c_alldata_s21: clean 81.1, robust 80.01, unseen 76.62

## Copied to models/

- `models/r5__ftr4_othown2_e4_r2c_s17.pt`
- `models/r5__ftr4_othown2_e4_r2c_s26.pt`
- `models/r5__ftr4_othown2_e4_r2c_s20.pt`
- `models/r5__ftr4_othown2_e4_r2c_alldata_s20.pt`
- `models/r5__ftr4_othown2_e4_r2c_alldata_s21.pt`
