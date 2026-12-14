# Round r11 (Dec 13 2026 night, Zenbook RTX 4070): r8 + expert demos + colour aug

Plan: `ai_outputs/TRAINING_PLAN_asuszenbook.md` ("Round r11"). `batch1.sh` (16 held-out runs + benchmark,
19:21-21:25), `batch2.sh` (4 all-data finals + benchmark, 21:25-22:13). ~80 s per epoch.

Data:
- `exp2_thr` = `exp2` (staff + own ×1 + expert ×2, 56 excluded, 52 65 held out) + the third room's 11 training
  trials (136). Expert ×2 is kept because r10 found ×3 no better.
- `exp2_thr_all` = `exp2_all` + all 17 third-room trials (150).

All runs: mnv3 classify, crop 110, `--label-smoothing 0.2 --no-hover-weight`.

## Held-out runs: mean over 4 seeds, flight settings, net correct turns (same − wrong at pilot turns)

Clean net, and the change under each perturbation (cond − clean). Gates: colour (hue, chswap) and dark ≥ −2.

| recipe | own clean | own hue / chswap | other clean (wr) | other hue / chswap / dark | third clean | expert clean (dark) | hover |
|---|---|---|---|---|---|---|---|
| **a** ftr8 + `both`, 4 ep (main bet) | 55.9 | −0.7 / +0.7 ✅ | 62.2 (4.4) | **−5.3** / −1.9 / **−2.7** | 54.0 | 49.9 (**−3.5**) | 0 |
| b ftr8 + `robust`, 4 ep | 55.7 | **−2.2** / −0.2 | 61.4 (4.6) | **−4.2** / −0.5 / −1.5 | 54.1 | 48.0 (**−2.5**) | 0 |
| c ftr3 + `both`, 4 ep | 65.9 ⚠ | **−3.1** / −0.7 | 60.0 (4.2) | **−3.7** / **−2.3** / −1.6 | 49.3 | 49.3 (**−2.9**) | 0 |
| **d** mnv3_all + `both`, 12 ep | 53.5 | −0.3 / +1.0 ✅ | 61.4 (**2.8**) | **−3.5** / −1.4 / −1.1 ✅ | 54.5 | **50.6** (−1.2 ✅) | 0 |
| r3 held-out runs (s0, s2) | 59.1 | −1.1 / **−2.7** | 61.6 (4.8) | −1.9 / +1.5 / −1.4 | 45.4 | 43.8 (−0.0) | 5% |
| r8 pick (s1) / r8 s0 | 58.8 / 56.7 | **−3.6 / −5.0** | 61.5 / 59.4 | −1.0 / +1.5 / −1.9 | **62.4** / 58.7 | 45.9 / 42.6 | 6-11% |
| r10 ftr3_exp2_e4 (4 seeds) | 65.2 ⚠ | **−4.1** / −1.6 | 60.5 (3.5) | **−4.0** / −0.8 / −0.2 | 38.1 | 47.5 | 0 |

⚠ The ftr3 runs start from the r3 pick, which was trained on own 8 19 30 41, so their own-heldout number is
optimistic. Seed spread is small (e.g. a: own 55.7-56.1, other hue −4.0 to −6.2; d: own 52.1-54.3, expert 49.6-52.5).
Full tables: `benchmark/report.md`, `benchmark/results.csv`.

### Against the plan's gates: **no recipe passes all four**
1. **Expert cases** (> 40.9 clearly): all pass (48.0-50.6). d is best.
2. **Colour** (hue, chswap ≥ −2 on own and other):
   - Fixed on our demos: `--aug both` brings r8's own hue/chswap loss from −3.6/−5.0 to −0.7/+0.7 (a) and
     −0.3/+1.0 (d). b (same as a without the colour aug) stays at −2.2 on hue, so the aug is what fixes it.
   - chswap (red ↔ blue, the demo-day case) passes on both sets for a, b and d.
   - **Hue on the other team's demos fails for every r11 and r10 model** (−3.5 to −5.3). The r3 and r8 runs pass
     it (−1.9 / −1.0). It goes with the hover fix: every model with 0% hover predictions loses 3.5-5.3 points there.
3. **Low light** (dark ≥ −2 on every set): only d passes. a loses 2.7 (other) and 3.5 (expert).
4. **No step back** (clean within ~2 of the best of r3/r8):
   - Other team: all pass.
   - Own held-out (honest numbers: a, b, d) are 3-6 points below r3's 59.1.
   - Third room: a, b and d are 54 vs r8's 62.4. That's a −8 loss: the expert demos dilute the 11 third-room trials.
     It's still +9 over r3.

So r11 trades a little ordinary-demo agreement for the expert cases and red/blue robustness. d (from scratch,
12 epochs) is the cleanest on robustness, and a (fine-tuned r8) stays closest to the model that flew 8/10.

## All-data finals (seeds 20, 21; `exp2_thr_all`; saw own, third and expert held-out trials)

| model | other clean (wr) | other hue / chswap / dark | own hue / chswap | hover |
|---|---|---|---|---|
| a `ftr8_exp2thr_both_e4_alldata_s20` | 59.9 (4.5) | −4.8 / −3.0 / −1.6 | −1.4 / +0.8 | 0 |
| a `..._alldata_s21` | 60.8 (3.4) | −5.8 / −1.6 / −0.5 | −0.8 / +1.2 | 0 |
| d `ftall_exp2thr_both_e12_alldata_s20` | 63.0 (3.1) | −7.0 / −4.2 / −4.9 | +0.2 / +1.0 | 0 |
| d `..._alldata_s21` | **63.4 (2.4)** | −5.1 / −3.6 / −1.5 | +0.2 / +2.2 | 0 |
| r8 pick | 61.5 (4.6) | −1.0 / +1.5 / −1.9 | −3.6 / −5.0 | 9% |
| r3 pick | 59.8 (5.8) | +0.5 / +2.1 / −1.0 | −2.0 / −1.6 | 8% |

`benchmark_alldata/`. The all-data d models lose more on the other team's colour shifts than their held-out runs did.

## Copied to `models/` (none flown)
- `r11__ftr8_exp2thr_both_e4_alldata_s21.pt`: **fly first, against r8.** It's the plan's main bet, closest to the
  flown r8. It keeps r8's other-team score, takes expert 45.9 → 49.9 (held-out runs), and fixes red/blue on our demos.
- `r11__ftall_exp2thr_both_e12_alldata_s21.pt`: second. Lowest other-team wrong-way (2.4), best expert, low-light gate.
- `r11__ftr8_exp2thr_both_e4_s3.pt`, `r11__ftall_exp2thr_both_e12_s0.pt`: held-out runs (honest numbers above).

Fly per the plan: the failure layouts (tight 2-gap, both walls), then 2 low-light and 2 red/blue-pole flights on
layouts r3 / r8 passed, then 3-4 ordinary layouts. Alternate with r8 and r3:

    python ai_outputs/fly_policy.py --ckpt models/r11__ftr8_exp2thr_both_e4_alldata_s21.pt --group 3 --camera 0 --smooth 0.7 --land-distance 3.15 --max-time 50 --record

(add `--stall-land 2.8 --hysteresis 0.1` for the option A/B, `training_results/fly_options/SUMMARY.md`).
