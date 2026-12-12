# Robustness rounds (r3): Zenbook, Dec 12 2026

Updated 2026-12-12 08:41. Held-out own demos 8 19 30 41, flight path (mask, smooth 0.7). clean = score on the held-out demos as recorded; robust = mean score under 7 fixed corruptions (dark, bright, lowcontrast, recolor, warm_shadow, blur_static, distort; `ai_outputs/robust_aug.py`); combined = (clean + robust) / 2. Eligible = mean clean pole agreement >= 67.0 (mnv3_all - 3.0) and mean robust pole agreement >= 65.1 (mnv3_all - 5.0).

Baseline `mnv3_all.pt`: clean 46.25 (poles 70.0, steer_final 31.2), robust 49.63 (poles 70.11), combined 47.94; dark 49.25, bright 52.6, lowcontrast 52.45, recolor 43.5, warm_shadow 47.25, blur_static 55.35, distort 47.0

## Recipes (mean over seeds)

| recipe | runs | combined | clean | robust | poles | robust poles | steer_final | robust steer | eligible |
|---|---|---|---|---|---|---|---|---|---|
| ft_comb1_e12_rob | 3 | 74.5 | 74.8 | 74.2 | 68.8 | 65.3 | 77.3 | 77.9 | yes |
| ft_comb1_e9_rob_ls2 | 15 | 74.5 | 74.9 | 74.1 | 69.2 | 65.5 | 77.5 | 78.0 | yes |
| ft_comb1_e9_rob | 7 | 74.5 | 74.8 | 74.1 | 69.5 | 65.7 | 77.2 | 77.8 | yes |
| ft_comb1_e9_rob_do5 | 8 | 74.4 | 74.7 | 74.0 | 70.2 | 66.4 | 76.7 | 77.4 | yes |
| ft_comb1_e6_rob | 3 | 74.3 | 74.6 | 73.9 | 69.9 | 66.4 | 76.4 | 77.3 | yes |
| ft_comb1_e9_rob_cut | 3 | 74.1 | 74.5 | 73.7 | 68.7 | 66.0 | 76.7 | 76.8 | yes |
| ft_comb1_e9_rob15 | 5 | 74.1 | 74.1 | 74.0 | 69.3 | 66.8 | 75.7 | 77.0 | yes |
| ft_comb1_e6_rob06 | 3 | 73.4 | 73.7 | 73.2 | 70.0 | 66.0 | 74.7 | 76.0 | yes |
| ft_comb1_e9_rob_lr5 | 3 | 73.3 | 73.5 | 73.2 | 69.7 | 66.2 | 75.1 | 76.4 | yes |
| ft_syn1_e4_rob | 2 | 73.0 | 73.3 | 72.8 | 69.3 | 65.8 | 74.0 | 75.3 | yes |
| ft_comb1_e6_rob15 | 3 | 72.8 | 72.6 | 73.0 | 69.9 | 67.1 | 73.1 | 75.4 | yes |
| ft_comb1_e6_both | 3 | 72.5 | 72.6 | 72.4 | 69.0 | 66.2 | 74.2 | 75.1 | yes |
| ft_comb1_e6_base | 3 | 72.5 | 72.3 | 72.6 | 68.6 | 65.3 | 73.3 | 75.4 | yes |
| ft_syn1_e4_base | 2 | 71.4 | 70.8 | 72.0 | 68.6 | 65.4 | 70.3 | 74.0 | yes |
| ft_comb2_e9_rob | 3 | 74.4 | 74.9 | 73.9 | 66.0 | 62.7 | 78.8 | 78.5 | no |
| scratch_syn1_e6_rob | 2 | 73.9 | 73.8 | 74.0 | 59.0 | 58.8 | 79.1 | 79.7 | no |

## Best runs

| run | combined | clean | robust | poles | robust poles | dark | bright | lowcontrast | recolor | warm_shadow | blur_static | distort |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ft_comb1_e9_rob_ls2_s2 | 75.02 | 75.65 | 74.38 | 70.8 | 65.86 | 75.05 | 74.95 | 75.85 | 73.5 | 71.65 | 76.85 | 72.8 |
| ft_comb1_e9_rob_ls2_s0 | 74.89 | 75.35 | 74.43 | 68.7 | 65.19 | 75.3 | 74.05 | 76.0 | 74.6 | 71.0 | 76.65 | 73.4 |
| ft_comb1_e9_rob_s2 | 74.88 | 75.5 | 74.26 | 70.5 | 66.17 | 75.3 | 74.85 | 75.9 | 72.8 | 71.4 | 76.7 | 72.9 |
| ft_comb1_e9_rob_ls2_s22 | 74.84 | 75.15 | 74.52 | 70.2 | 66.03 | 75.7 | 75.1 | 76.1 | 73.5 | 71.6 | 76.95 | 72.7 |
| ft_comb1_e9_rob_s1 | 74.81 | 75.05 | 74.57 | 70.0 | 65.9 | 75.55 | 74.25 | 76.2 | 74.6 | 72.05 | 76.6 | 72.75 |
| ft_comb1_e12_rob_s1 | 74.8 | 75.05 | 74.54 | 68.5 | 64.9 | 76.35 | 74.3 | 75.55 | 74.95 | 71.8 | 76.25 | 72.6 |
| ft_comb1_e9_rob15_s0 | 74.76 | 75.05 | 74.47 | 69.6 | 67.2 | 75.75 | 74.6 | 75.55 | 73.6 | 72.0 | 76.8 | 73.0 |
| ft_comb2_e9_rob_s2 | 74.75 | 75.3 | 74.2 | 66.2 | 63.64 | 74.55 | 73.5 | 75.35 | 74.25 | 72.0 | 76.55 | 73.2 |
| ft_comb1_e9_rob_ls2_s1 | 74.75 | 74.75 | 74.76 | 69.1 | 65.53 | 76.95 | 74.2 | 75.55 | 74.9 | 71.9 | 76.65 | 73.2 |
| ft_comb1_e9_rob_s11 | 74.73 | 75.15 | 74.31 | 70.3 | 66.16 | 76.0 | 74.35 | 75.05 | 73.1 | 72.5 | 76.15 | 73.0 |
| ft_comb1_e9_rob_ls2_s11 | 74.63 | 74.75 | 74.52 | 69.4 | 66.29 | 76.55 | 74.15 | 75.35 | 73.25 | 72.45 | 76.3 | 73.6 |
| ft_comb1_e12_rob_s0 | 74.63 | 75.05 | 74.21 | 68.1 | 65.01 | 74.8 | 74.1 | 76.25 | 73.7 | 71.8 | 76.7 | 72.15 |

All-data finals (trained on the held-out demos too, so their clean score is not fair; the robust score still says something about the corruptions):

- ft_comb1_e9_rob_ls2_alldata_s20: clean 81.95, robust 81.03
- ft_comb1_e9_rob_ls2_alldata_s21: clean 82.35, robust 81.48

## Copied to models/

- `models/r3__ft_comb1_e9_rob_ls2_s2.pt`
- `models/r3__ft_comb1_e9_rob_ls2_s0.pt`
- `models/r3__ft_comb1_e9_rob_s2.pt`
- `models/r3__ft_comb1_e9_rob_ls2_alldata_s20.pt`
- `models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt`
