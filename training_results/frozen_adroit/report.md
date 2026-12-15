# Frozen-backbone benchmark (Adroit, Dec 15 2026; copied from results/bench/report.md)

Sets: heldout, heldout_other, heldout_third, heldout_expert. Conditions: clean, dark, bright, hue, chswap, static. Flight settings: mask + EMA 0.7.

## Ranking: net correct turns (same - wrong way, flight settings), mean over sets

| checkpoint | clean | dark | bright | hue | chswap | static | mean all | worst drop | CPU ms (p95) |
|---|---|---|---|---|---|---|---|---|---|
| r12__scr_b21t3_e12_s3 | 57.7 | 59.1 | 56.9 | 58.3 | 56.8 | 54.9 | **57.3** | -2.8 | 9 (9) |
| frozen__dinov2_b21t3_s3 | 57.4 | 57.8 | 53.4 | 55.5 | 52.4 | 50.4 | **54.5** | -7.0 | 64 (64) OVER 50 |
| frozen__depth_anything_v2_b21t3_s3 | 57.4 | 61.4 | 50.7 | 55.6 | 53.5 | 48.0 | **54.4** | -9.3 | 84 (86) OVER 50 |
| frozen__depth_anything_v2_b21t3_s0 | 57.1 | 61.1 | 50.7 | 56.1 | 55.4 | 44.7 | **54.2** | -12.4 | 83 (83) OVER 50 |
| frozen__dinov2_b21t3_s0 | 55.1 | 54.9 | 52.5 | 55.7 | 51.9 | 51.0 | **53.5** | -4.1 | 63 (64) OVER 50 |
| frozen__depth_anything_v2_b21t3_s1 | 54.7 | 59.8 | 52.3 | 53.1 | 51.3 | 46.8 | **53.0** | -7.9 | 83 (84) OVER 50 |
| frozen__dinov2_b21t3_s2 | 55.3 | 57.6 | 50.7 | 55.5 | 51.8 | 46.7 | **52.9** | -8.6 | 64 (64) OVER 50 |
| frozen__dinov2_b21t3_s1 | 54.9 | 57.5 | 52.6 | 53.8 | 51.0 | 46.6 | **52.7** | -8.3 | 64 (64) OVER 50 |
| frozen__depth_anything_v2_b21t3_s2 | 53.9 | 56.9 | 50.7 | 51.5 | 49.9 | 43.0 | **51.0** | -10.9 | 83 (84) OVER 50 |

## Clean frames per set

| checkpoint | set | acc | loss | turn_rec | same | wrong | net_flt | jitter | jitter_flt |
|---|---|---|---|---|---|---|---|---|---|
| frozen__depth_anything_v2_b21t3_s0 | heldout | 65.4 | 0.980 | 61.4 | 60.2 | 1.2 | 59.0 | 0.129 | 0.048 |
| frozen__depth_anything_v2_b21t3_s1 | heldout | 65.5 | 0.978 | 60.8 | 59.6 | 1.2 | 57.9 | 0.121 | 0.036 |
| frozen__depth_anything_v2_b21t3_s2 | heldout | 65.5 | 0.990 | 58.8 | 58.1 | 0.6 | 57.9 | 0.104 | 0.041 |
| frozen__depth_anything_v2_b21t3_s3 | heldout | 65.4 | 0.983 | 60.8 | 60.2 | 0.6 | 58.4 | 0.129 | 0.045 |
| frozen__dinov2_b21t3_s0 | heldout | 68.2 | 0.979 | 60.6 | 59.4 | 1.2 | 58.1 | 0.132 | 0.042 |
| frozen__dinov2_b21t3_s1 | heldout | 68.3 | 0.969 | 59.6 | 58.8 | 0.8 | 61.0 | 0.122 | 0.050 |
| frozen__dinov2_b21t3_s2 | heldout | 68.5 | 0.966 | 61.6 | 61.0 | 0.6 | 62.0 | 0.139 | 0.058 |
| frozen__dinov2_b21t3_s3 | heldout | 67.1 | 0.976 | 62.0 | 61.0 | 1.0 | 62.6 | 0.151 | 0.057 |
| r12__scr_b21t3_e12_s3 | heldout | 63.3 | 0.983 | 56.7 | 55.9 | 0.8 | 57.7 | 0.122 | 0.051 |
| frozen__depth_anything_v2_b21t3_s0 | heldout_other | 63.7 | 1.039 | 63.1 | 59.1 | 4.0 | 58.9 | 0.193 | 0.061 |
| frozen__depth_anything_v2_b21t3_s1 | heldout_other | 63.1 | 1.040 | 62.6 | 59.1 | 3.5 | 56.4 | 0.182 | 0.068 |
| frozen__depth_anything_v2_b21t3_s2 | heldout_other | 64.5 | 1.022 | 63.9 | 58.8 | 5.1 | 55.5 | 0.209 | 0.076 |
| frozen__depth_anything_v2_b21t3_s3 | heldout_other | 62.5 | 1.034 | 67.4 | 63.1 | 4.2 | 61.8 | 0.204 | 0.078 |
| frozen__dinov2_b21t3_s0 | heldout_other | 64.2 | 1.029 | 61.1 | 55.4 | 5.8 | 51.5 | 0.173 | 0.070 |
| frozen__dinov2_b21t3_s1 | heldout_other | 63.0 | 1.042 | 54.5 | 49.2 | 5.2 | 43.6 | 0.190 | 0.059 |
| frozen__dinov2_b21t3_s2 | heldout_other | 62.9 | 1.047 | 53.5 | 51.5 | 2.0 | 50.2 | 0.165 | 0.056 |
| frozen__dinov2_b21t3_s3 | heldout_other | 63.4 | 1.015 | 58.2 | 54.6 | 3.6 | 51.8 | 0.201 | 0.072 |
| r12__scr_b21t3_e12_s3 | heldout_other | 67.1 | 1.004 | 71.4 | 69.1 | 2.2 | 69.0 | 0.144 | 0.060 |
| frozen__depth_anything_v2_b21t3_s0 | heldout_third | 58.3 | 1.096 | 65.2 | 60.1 | 5.2 | 52.6 | 0.192 | 0.071 |
| frozen__depth_anything_v2_b21t3_s1 | heldout_third | 59.0 | 1.094 | 66.1 | 61.4 | 4.7 | 55.7 | 0.203 | 0.083 |
| frozen__depth_anything_v2_b21t3_s2 | heldout_third | 57.4 | 1.096 | 66.6 | 61.4 | 5.2 | 56.6 | 0.198 | 0.075 |
| frozen__depth_anything_v2_b21t3_s3 | heldout_third | 57.8 | 1.091 | 65.4 | 60.4 | 5.0 | 54.9 | 0.197 | 0.077 |
| frozen__dinov2_b21t3_s0 | heldout_third | 60.2 | 1.075 | 65.7 | 61.6 | 4.2 | 54.9 | 0.174 | 0.065 |
| frozen__dinov2_b21t3_s1 | heldout_third | 59.1 | 1.086 | 69.6 | 65.2 | 4.3 | 61.4 | 0.171 | 0.057 |
| frozen__dinov2_b21t3_s2 | heldout_third | 59.0 | 1.084 | 65.9 | 61.9 | 4.0 | 56.9 | 0.188 | 0.075 |
| frozen__dinov2_b21t3_s3 | heldout_third | 58.5 | 1.095 | 67.4 | 62.7 | 4.7 | 57.6 | 0.192 | 0.066 |
| r12__scr_b21t3_e12_s3 | heldout_third | 58.5 | 1.073 | 65.6 | 60.4 | 5.2 | 55.4 | 0.159 | 0.065 |
| frozen__depth_anything_v2_b21t3_s0 | heldout_expert | 52.0 | 1.231 | 67.8 | 63.6 | 4.1 | 57.9 | 0.307 | 0.139 |
| frozen__depth_anything_v2_b21t3_s1 | heldout_expert | 55.2 | 1.200 | 60.7 | 56.6 | 4.1 | 48.8 | 0.326 | 0.127 |
| frozen__depth_anything_v2_b21t3_s2 | heldout_expert | 56.8 | 1.198 | 55.0 | 51.2 | 3.7 | 45.5 | 0.304 | 0.130 |
| frozen__depth_anything_v2_b21t3_s3 | heldout_expert | 53.3 | 1.211 | 63.2 | 60.3 | 2.9 | 54.5 | 0.354 | 0.142 |
| frozen__dinov2_b21t3_s0 | heldout_expert | 58.4 | 1.156 | 61.6 | 59.1 | 2.5 | 55.8 | 0.271 | 0.119 |
| frozen__dinov2_b21t3_s1 | heldout_expert | 58.4 | 1.104 | 59.5 | 56.6 | 2.9 | 53.7 | 0.291 | 0.120 |
| frozen__dinov2_b21t3_s2 | heldout_expert | 58.7 | 1.119 | 57.0 | 55.8 | 1.2 | 52.1 | 0.269 | 0.104 |
| frozen__dinov2_b21t3_s3 | heldout_expert | 59.3 | 1.140 | 65.7 | 62.0 | 3.7 | 57.9 | 0.304 | 0.123 |
| r12__scr_b21t3_e12_s3 | heldout_expert | 57.3 | 1.183 | 58.3 | 56.2 | 2.1 | 48.8 | 0.209 | 0.098 |

## Action distribution, clean frames, all sets pooled (% policy raw / flight / pilot)

- **frozen__depth_anything_v2_b21t3_s0**: right 7/7/4, left 3/3/5, fwd-right 13/12/14, fwd 56/57/60, fwd-left 21/21/17
- **frozen__depth_anything_v2_b21t3_s1**: right 6/6/4, left 3/3/5, fwd-right 13/12/14, fwd 58/59/60, fwd-left 20/20/17
- **frozen__depth_anything_v2_b21t3_s2**: right 6/6/4, left 3/3/5, fwd-right 12/11/14, fwd 59/60/60, fwd-left 20/21/17
- **frozen__depth_anything_v2_b21t3_s3**: right 6/7/4, left 3/2/5, fwd-right 13/12/14, fwd 56/57/60, fwd-left 22/22/17
- **frozen__dinov2_b21t3_s0**: right 5/5/4, left 4/3/5, fwd-right 12/12/14, fwd 60/61/60, fwd-left 19/19/17
- **frozen__dinov2_b21t3_s1**: right 5/5/4, left 3/3/5, fwd-right 11/11/14, fwd 61/61/60, fwd-left 19/20/17
- **frozen__dinov2_b21t3_s2**: right 5/4/4, left 3/3/5, fwd-right 12/11/14, fwd 61/63/60, fwd-left 19/19/17
- **frozen__dinov2_b21t3_s3**: right 6/6/4, left 3/3/5, fwd-right 12/11/14, fwd 59/60/60, fwd-left 20/20/17
- **r12__scr_b21t3_e12_s3**: right 4/4/4, left 2/2/5, fwd-right 13/13/14, fwd 57/59/60, fwd-left 23/23/17
