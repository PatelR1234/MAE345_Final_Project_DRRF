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

## Dec 11 2026: retrained on staff + own demos (ASUS Zenbook, RTX 4070)

`python ai_outputs/training_queue.py --machine asuszenbook` (5.1 h, 44 runs, all classify mnv3, crop 110,
`--train-all`). Scored with `score_heldout.py` on held-out own demos 8 19 30 41 (flight mask, smooth 0.7):
score = (side + steer_final) / 2. Those demos are from the same session as the training demos, so the numbers are
optimistic: rank with them, decide with flights. Full table: `training_results/asuszenbook/SUMMARY.md`.

| recipe (mean over seeds) | runs | score | side | poles | steer_final |
|---|---|---|---|---|---|
| `mnv3_all.pt` (baseline, flies today) | - | 46.3 | 61.3 | **70.0** | 31.2 |
| scratch, own demos x1, 7 epochs | 13 | **75.2** | 69.8 | 62.0 | 80.6 |
| scratch, own x1, 12 epochs | 22 | 74.7 | 68.7 | 60.0 | 80.8 |
| scratch, own x3, 7 epochs | 3 | 74.7 | 68.1 | 59.3 | 81.3 |
| fine-tune mnv3_all, own x3, 3 epochs | 3 | 72.7 | 69.9 | 65.3 | 75.4 |
| scratch, own x5, 7 epochs | 3 | 72.6 | 67.2 | 58.9 | 78.0 |

- Own demos fix the final straight: steer_final (steering onto the box when the pilot did) goes from 31% to ~80%
  in every recipe.
- Cost: pole steering drops 5-11 points. No recipe stayed within the queue's 3-point tolerance, so it copied
  nothing to `models/`; the two below were copied by hand to flight-test.
- Own-demo weight x3 / x5 and 12 epochs didn't help over x1 / 7 epochs: differences are seed noise (+-2).

Copied to `models/` (flight-test both against `mnv3_all.pt`; fall back if they clip poles):

| file | score | side | poles | steer_final | why |
|---|---|---|---|---|---|
| `asuszenbook__scratch_comb1_e7_s12.pt` | 77.75 | 72.3 | 66.3 | 83.2 | best run overall |
| `asuszenbook__ft_comb3_e3_s2.pt` | 73.45 | 70.9 | 66.8 | 76.0 | best pole steering of all 44 runs |

### Round 2 (`--machine asuszenbook_r2`, Dec 11 15:15-19:15, 53 runs): fine-tunes of mnv3_all only

Aimed at the middle of the poles vs steer_final tradeoff (Mac `ft_comb1_e6` = 68.2 / 72.6, `ft_comb3_e3` = 65 / 76).
Full table: `training_results/asuszenbook_r2/SUMMARY.md`.

| recipe (mean over seeds) | runs | score | poles | steer_final | poles >= 67 |
|---|---|---|---|---|---|
| own x2, 3 epochs | 16 | 71.9 | 67.6 | 72.9 | yes |
| own x3, 3 epochs, lr 5e-5 | 31 | 71.6 | 67.3 | 72.9 | yes |
| own x1, 10 epochs | 3 | 72.7 | 66.9 | 74.3 | no (by 0.1) |
| own x2, 6 epochs | 3 | 72.4 | 65.2 | 74.7 | no |

- No recipe beats the Mac's `ft_comb1_e6` (71.9 / 68.2 / 72.6) beyond seed noise: every fine-tune lies on the same
  poles vs steer_final line. Training choices pick a point on it; they don't move it. Flights should decide.
- Copied to `models/` by the queue: `asuszenbook_r2__ft_comb1_e10_s1.pt` (73.35, poles 67.8, steer_final 74.7),
  `asuszenbook_r2__ft_comb3_e3_lr5e-5_s1.pt` (72.95, 67.2, 75.3), `asuszenbook_r2__ft_comb2_e3_s30.pt` (72.8, 67.4, 74.3),
  and two all-data retrains `asuszenbook_r2__ft_comb3_e3_lr5e-5_alldata_s20/s21.pt` (also trained on the held-out
  demos, so their 79-80 held-out scores are not fair).

## Robustness rounds (r3, Zenbook, Dec 12 2026 01:12-08:41, 70 runs): lighting / contrast / colour / distortion

Goal: keep the policy working under lighting changes, low contrast, recoloured obstacles, blur/static and lens
distortion (demo day has a lighting-change and a different-colour flight). Full tables: `training_results/r3/SUMMARY.md`.

- New augmentation (`ai_outputs/robust_aug.py`, `train.py --aug robust`): one GPU transform = barrel distortion, small
  rotation/shift, keystone, gain, contrast, gamma, saturation, hue rotation, grayscale, white balance, a lighting
  gradient or band (shadow / spotlight), blur, noise, analog static. The same code renders synthetic demos and the test sets.
- New test: the held-out own demos (8 19 30 41) under 7 fixed corruptions (dark, bright, lowcontrast, recolor,
  warm_shadow, blur_static, distort; `ai_outputs/score_robust.py`). robust = mean score over them,
  combined = (clean + robust) / 2. Eligible = clean poles >= 67.0 and robust poles >= 65.1 (mnv3_all - 5).
- Synthetic demos (`ai_outputs/make_synthetic.py`: 2 re-rendered copies of every staff + own demo, one random scene
  per flight, 59k frames) did NOT help: 71.4-73.0 vs 72.5-74.5 with real data + on-the-fly aug. From scratch on them
  fails poles (59).

| recipe (fine-tune mnv3_all, staff + own x1, lr 1e-4) | runs | combined | clean | robust | poles | robust poles | steer_final |
|---|---|---|---|---|---|---|---|
| baseline `mnv3_all.pt` (no fine-tune) | | 47.9 | 46.2 | 49.6 | 70.0 | 70.1 | 31.2 |
| 6 epochs, default aug (= Mac `ft_comb1_e6`) | 3 | 72.5 | 72.3 | 72.6 | 68.6 | 65.3 | 73.3 |
| 6 epochs, robust aug | 3 | 74.3 | 74.6 | 73.9 | 69.9 | 66.4 | 76.4 |
| 9 epochs, robust aug | 7 | 74.5 | 74.8 | 74.1 | 69.5 | 65.7 | 77.2 |
| 9 epochs, robust aug, label smoothing 0.2 | 15 | 74.5 | 74.9 | 74.1 | 69.2 | 65.5 | 77.5 |
| 9 epochs, robust aug, dropout 0.5 | 8 | 74.4 | 74.7 | 74.0 | 70.2 | 66.4 | 76.7 |
| 9 epochs, robust aug x1.5 strength | 5 | 74.1 | 74.1 | 74.0 | 69.3 | 66.8 | 75.7 |
| 9 epochs, robust + default aug | 3 | 72.5 | 72.6 | 72.4 | 69.0 | 66.2 | 74.2 |
| own x2, 9 epochs, robust aug | 3 | 74.4 | 74.9 | 73.9 | 66.0 | 62.7 | 78.8 (not eligible) |

- The fine-tune on own demos already fixes most of the corruption gap (mnv3_all 49.6 -> 72.6 robust); the robust
  aug adds ~+2 clean / +1.5 robust and +3-4 steer_final over the default aug. Hardest corruptions: warm_shadow and
  distort (~71-73 vs ~75-77 for the others).
- Past that every recipe (9 / 12 epochs, label smoothing, dropout, cutout, lr 5e-5, stronger aug) is within seed
  noise (+-0.5) of 74.5. Model soups (weight averages of 4-5 seeds, `ai_outputs/soup.py`) score the member average
  (`training_results/r3/soup_scores.csv`), so none were kept.

Copied to `models/`:

| file | combined | clean | robust | poles | robust poles |
|---|---|---|---|---|---|
| `r3__ft_comb1_e9_rob_ls2_s2.pt` | 75.02 | 75.65 | 74.38 | 70.8 | 65.86 |
| `r3__ft_comb1_e9_rob_ls2_s0.pt` | 74.89 | 75.35 | 74.43 | 68.7 | 65.19 |
| `r3__ft_comb1_e9_rob_s2.pt` | 74.88 | 75.5 | 74.26 | 70.5 | 66.17 |
| `r3__ft_comb1_e9_rob_ls2_alldata_s20.pt`, `_s21.pt` | + the 4 held-out demos (81.5 / 81.9 on them: not fair) | | | | |

## Round r4 (Zenbook, Dec 12 2026 11:00-14:44, 24 runs): unseen corruptions, v2 aug, consistency, distillation

Full tables: `training_results/r4/SUMMARY.md`.

- **New, fairer test**: r3's 7 corruptions come from the same code as the training augmentation. `ai_outputs/unseen_corrupt.py`
  adds 6 that no augmentation makes (heavy JPEG, nearest-neighbour pixelation, lens flare, hard window-stripe shadows,
  magenta tint, fog). unseen = mean score over them; total = (clean + robust + unseen) / 3 ranks r4. r3 reference
  runs were rescored on them (`refs.csv`).
- **v2 aug** (`train.py --aug robust2`, `robust_aug.v2_extra`): robust aug + motion blur, hard-edged shadows,
  bilinear resolution drop, random colour mixing.
- **consistency** (`--consistency 1`): extra KL loss pulling the prediction on the augmented frame towards the model's own
  (detached) prediction on the clean frame.
- **distillation** (`--distill CKPT --distill-weight w`): a teacher sees the clean frame, the student the augmented one.

| recipe (fine-tune mnv3_all, staff + own x1, 9 epochs, ls 0.2) | runs | total | clean | robust | unseen | poles | unseen poles | steer_final |
|---|---|---|---|---|---|---|---|---|
| baseline `mnv3_all.pt` | | 48.3 | 46.2 | 49.6 | 49.1 | 70.0 | 65.9 | 31.2 |
| r3 old aug, 6 epochs (control) | 3 | 71.8 | 72.3 | 72.6 | 70.6 | 68.6 | 61.9 | 73.3 |
| r3 best: robust aug (`r3__ft_comb1_e9_rob_ls2`) | 3 | 74.1 | 75.2 | 74.5 | 72.6 | 69.5 | 62.3 | 77.9 |
| v2 aug | 2 | 73.8 | 74.9 | 74.3 | 72.1 | 69.0 | 64.7 | 77.9 |
| **v2 aug + consistency** | 9 | **74.3** | 75.2 | 75.0 | 72.7 | 69.6 | 66.2 | 77.7 |
| v2 aug + distill r3 best (weight 1) | 5 | 73.8 | 74.7 | 74.4 | 72.4 | 70.5 | 67.1 | 76.6 |
| v2 aug + distill mnv3_all, own x2 (weight 0.3) | 2 | 72.5 | 73.2 | 73.1 | 71.3 | 68.6 | 67.4 | 74.7 |
| v2 aug + distill mnv3_all (weight 1) | 1 | 67.0 | 69.0 | 67.7 | 64.4 | 72.7 | 69.7 | 66.4 |

- The r3 robust aug is a real gain, not test-set overlap: +2 on the unseen corruptions too (70.6 -> 72.6).
- Every fine-tune loses pole steering on unseen corruptions (mnv3_all 65.9 -> r3 62.3). v2 + consistency wins it back
  (66.2) at the same total and steer_final; distilling from the r3 model holds poles best (70.5 clean, 67.1 unseen) for
  -1 steer_final. Total stays at ~74: the poles vs steer line moved a little, the plateau didn't.
- Distilling from mnv3_all keeps its pole skill (72.7 clean) but also its weak aim at the box (steer_final 66-75):
  the same tradeoff as before, so dropped after seed 0.
- Hardest corruption for every model: hard window-stripe shadows (~60-63 vs 71-77 for the rest; mnv3_all 45).
  v2's random hard shadows didn't fix it.

Copied to `models/`:

| file | total | clean | robust | unseen | poles | unseen poles | steer_final |
|---|---|---|---|---|---|---|---|
| `r4__ft_comb1_e9_rob2_cons_s13.pt` | 75.08 | 76.6 | 75.67 | 72.96 | 70.5 | 66.6 | 79.5 |
| `r4__ft_comb1_e9_rob2_cons_s10.pt` | 74.71 | 75.65 | 75.5 | 72.98 | 70.2 | 66.4 | 77.4 |
| `r4__ft_comb1_e9_rob2_cons_s19.pt` | 74.65 | 75.85 | 75.29 | 72.8 | 70.2 | 66.0 | 78.8 |
| `r4__ft_comb1_e9_rob2_kdr3_s18.pt` (by hand: best poles) | 74.37 | 75.7 | 74.83 | 72.57 | 70.6 | 66.7 | 78.4 |
| `r4__ft_comb1_e9_rob2_cons_alldata_s20.pt`, `_s21.pt` | + the 4 held-out demos (77.4 / 77.3: not fair) | | | | | | |

## Round r5 (Zenbook, Dec 12 21:39 - Dec 13 08:00 2026, 64 runs): the other team's demos (`all_traj.zip`)

Data: 60 trials from another team (`other_team_data/`, git-ignored, not pushed), same course format (crop 110, ~16.8 Hz,
0.2 m/s keys: forward / left / right / diagonals only), two sessions (trials 1-30 Dec 10, 31-60 Dec 12), same room and
goal box as ours, many pole layouts and colours (pink, yellow, purple, red, orange, light blue). Checked with
`ai_outputs/inspect_demos.py` (report in `eval_videos/other_team/`): no missing images, no duplicates of our or the
staff demos, commanded vy matches measured vy (r 0.93-0.99), camera not mirrored. Excluded: 26 (position estimate went
negative), 33 (estimate froze). Held out for scoring: 5 15 24 40 50 57 (`train_data/heldout_other`) -> `other`,
total4 = (clean + robust + unseen + other) / 4.

| recipe (v2 aug + consistency, ls 0.2) | runs | total4 | total | other | other poles | poles | robust poles | unseen poles | steer_final |
|---|---|---|---|---|---|---|---|---|---|
| baseline `mnv3_all.pt` | | 50.9 | 48.3 | 58.8 | 64.8 | 70.0 | 70.1 | 65.9 | 31.2 |
| r3 best (`r3__ft_comb1_e9_rob_ls2_s2`, no other-team data) | 1 | 75.7 | 74.2 | 80.3 | 66.1 | 70.8 | 65.9 | 62.1 | 77.7 |
| r4 best (`r4__ft_comb1_e9_rob2_cons`, no other-team data) | 3 | 76.0 | 74.8 | 79.6 | 62.9 | 70.3 | 67.0 | 66.3 | 78.6 |
| from r4 s13, + other x1 + own x2, 4 ep, lr 5e-5 (`ftr4_othown2_e4_r2c`) | 25 | 75.5 | **75.1** | 76.9 | 57.0 | 70.7 | 68.7 | 68.1 | 77.6 |
| same, 6 ep | 13 | 75.4 | 75.0 | 76.5 | 56.5 | 69.8 | 68.3 | 68.2 | 78.0 |
| from mnv3_all, staff + other x1 + own x2, 9 ep (`ft_oth1own2_e9_r2c`) | 8 | 75.4 | 75.1 | 76.1 | 54.8 | 68.2 | 66.9 | 66.8 | 79.4 |
| from r4 s13, + other x1 + own x1, 4-6 ep (3 variants) | 9 | 74.8-75.1 | 75.0-75.4 | 73.8-74.3 | 55-56 | 70.8-71.3 | 68.8-69.1 | 68.2-68.5 | 77.2-77.6 |
| from mnv3_all, + other x1 + own x1, 6-9 ep | 4 | 73.0-74.1 | 73.3-74.6 | 72.0-72.8 | 53-54 | 68.5-69.2 | 67.7-68.4 | 67.0-67.4 | 74.2-77.4 |

- On our own course and under corruptions the other team's data helps a little: total 75.1 vs 74.8, and pole agreement
  under corruptions 68.7 / 68.1 vs 67.0 / 66.3 (more pole colours and layouts). Starting from the r4 model (lower LR,
  4 epochs) keeps pole steering best; own demos x2 keeps the aim at the box.
- On the other team's held-out trials, training on their data LOWERS the score (other poles 63-66 -> 55-57). The
  per-trial breakdown is very noisy (trial 15: 76 -> 36, trial 40: 47 -> 27, trials 24 and 57 improve): pole
  side-agreement there mostly measures which way around an ambiguous layout their pilot went, so treat `other` as weak
  evidence. The box-aiming part of it (other steer_final ~85) is fine for every fine-tune.
- Still the same plateau (total ~75): differences between recipes are about seed noise. Fly to decide: these are
  fine-tuned from r4, and on Dec 12 r4 flew worse than r3 (3 / 7 goals vs 7 / 8) despite similar offline scores.

Copied to `models/`:

| file | total4 | total | clean | robust | unseen | poles | unseen poles | steer_final |
|---|---|---|---|---|---|---|---|---|
| `r5__ftr4_othown2_e4_r2c_s17.pt` | 76.49 | 75.75 | 76.15 | 76.71 | 74.39 | 71.2 | 68.4 | 78.8 |
| `r5__ftr4_othown2_e4_r2c_s26.pt` | 76.06 | 75.47 | 75.8 | 76.22 | 74.38 | 71.4 | 67.7 | 78.1 |
| `r5__ftr4_othown2_e4_r2c_s20.pt` | 76.0 | 75.81 | 76.95 | 76.27 | 74.2 | 72.1 | 69.1 | 79.5 |
| `r5__ft_oth1own2_e9_r2c_s1.pt` | 75.77 | 75.73 | 76.45 | 76.73 | 74.01 | 67.8 | 66.6 | 80.8 |
| `r5__ft_oth1own2_e9_r2c_s14.pt`, `_s11.pt` | 75.4 | 75.0 | 75.9 | 75.6 | 73.4 | 68.1 | 66.0 | 79.8 |
| `r5__ftr4_othown2_e4_r2c_alldata_s20.pt`, `_s21.pt` | + the held-out own and other-team demos (79.3 / 79.5: not fair) | | | | | | | |
| `r5__ft_oth1own2_e9_r2c_alldata_s20.pt`, `_s21.pt` | same (83.3 / 83.1: not fair) | | | | | | | |

Raw: `training_results/r5/` (SUMMARY.md, scores.csv, refs.csv, queue.log).

## Round r6 (Zenbook, Dec 13 2026 10:20-12:30): overfitting check on another team's demos

Why: r3 and r4 score the same on our held-out demos (r4 slightly better under corruptions), but r3 flew 7 / 8 and
r4 3 / 7 with 2 pole hits (Dec 12). Literature: offline error predicts closed-loop driving only weakly, and a
validation set from a different environment predicts it better (Codevilla et al. ECCV 2018); behaviour cloning
overfits low-diversity data and varies a lot between seeds (Codevilla et al. ICCV 2019). So every r3 / r4 recipe
checkpoint (none trained on other-team data) was rescored on the other team's 6 held-out demos with
`ai_outputs/overfit_check.py`. Their pilot steers in 45% of pole-section frames vs our 30%, so the key metric is
style-independent: **wrong-way** = of the pole-section frames where the pilot steered, % where the policy steered
the opposite way.

| recipe (other team's held-out demos, not trained on) | seeds | wrong-way | same way | pole agreement | our held-out score |
|---|---|---|---|---|---|
| r3: ft mnv3_all, robust aug, ls 0.2, 9 epochs | 6 (15 for agreement) | 8.7 +- 1.2 | 48.2 | 65.95 +- 0.67 | 74.9 |
| r4: robust2 aug + consistency, 9 epochs | 6 (10) | **13.2 +- 1.6** | 42.7 | 63.48 +- 1.19 | 75.1 |
| **r6: r3 recipe, 15 epochs** | 3 (4) | **7.0 +- 1.3** | 51.5 | **68.0 +- 0.9** | 74.6 |
| flown r3 pick `r3__..._alldata_s21` (7 / 8 goals) | | 9.5 | 48.4 | 65.6 | |
| flown r4 pick `r4__..._alldata_s20` (3 / 7 goals) | | 13.4 | 41.7 | 63.7 | |

- The out-of-team test agrees with the flights; our held-out set does not (r3 69.2 vs r4 69.5 pole agreement;
  wrong-way ~0% for every model there). Within r4, seeds better on our held-out poles are worse on theirs (r = -0.73).
- Stronger augmentation generalises worse out of team (aug strength 0.6 / 1.0 / 1.5: 67.1 / 65.7 / 62.9 pole
  agreement); r4's gains under our synthetic corruptions did not transfer.
- Training longer is not overfitting: out-of-team pole agreement rises with epochs (seed 0: 63.9 at epoch 1, 66.9 at 5,
  68.8 at 9, 69.3 at 12, 68.8 at 15 of a 15-epoch schedule); 20 epochs plateaus (wrong-way 5.3%, pole agreement 68.7) while our held-out pole agreement
  keeps falling (64.2), so 15 is the stopping point. Cost: lower pole agreement under our synthetic corruptions
  (robust poles 63.8 vs 65.5), the metric that preferred r4.
- 15 epochs with weaker augmentation (`--aug-strength 0.6`, 3 seeds, batch 4): wrong-way out of team 4.5% (3.5 / 3.7 / 6.2) vs 7.0%, pole agreement 69.8 vs 68.0, but other-team steer_final 81.5 vs 84.8 (weaker aim at the box) and robust / unseen 73.5 / 71.3 vs 73.9 / 72.2. Promising next recipe (all-data version + more seeds); no model copied.
- SWA (averaging the last epochs' weights) and weight decay 0.05: no gain beyond seed noise.
- Replay of the Dec 10 misses (`replay_flights.py`, Dec 10 frames from `MAE345_flight_data_2026-12-10.zip`; `training_results/r6/replay_dec10.txt`): toward the box r3 pick 95.4%, r4 pick 95.6%, r6 alldata_s20 94.7% / s21 95.4% / s0 94.5%, r5 91.0-91.4%, never away. It can't separate r3 from r4 either (r4 flew worse), so it only rules out models that stop aiming at the box.
- Copied: `r6__ft_comb1_e15_rob_ls2_alldata_s20.pt` (wrong-way 5.8%, pole agreement 67.6), `_alldata_s21.pt` (8.3%,
  65.3), `r6__ft_comb1_e15_rob_ls2_s0.pt` (5.6%, 68.8), `_s1.pt` (7.9%, 68.6). Details: `training_results/r6/SUMMARY.md`.

