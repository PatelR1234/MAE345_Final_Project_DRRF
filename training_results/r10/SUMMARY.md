# Round r10 (Dec 13 2026 evening, Zenbook RTX 4070): r3 + expert demos of its failure cases

Plan: `ai_outputs/TRAINING_PLAN_asuszenbook.md` ("Round r10"), run as written. Scripts `batch1.sh` (12 held-out runs +
benchmark, 17:52-18:50) and `batch2.sh` (2 all-data finals + benchmark, 18:52-19:05). ~2 min per epoch (the plan
guessed 1-1.5).

Data: expert demos = own trials 44-71 (zip SHA-256 checked, images only extracted), 56 excluded (no state),
52 + 65 held out (`train_data/heldout_expert`, as trial_152 / trial_165). `exp2` = staff + own ×1 + expert ×2
(125 trials), `exp3` = expert ×3 (150), `exp2_all` = everything, nothing held out (133).
All runs: mnv3 classify, crop 110, `--aug robust --label-smoothing 0.2 --no-hover-weight`.

## Result: winner = `ftr3_exp2_e4` (fine-tune the r3 pick, lr 5e-5, 4 epochs, expert ×2): the plan's main bet

Mean over 4 seeds (0-3), clean frames, flight settings (mask + EMA 0.7). net = same-way − wrong-way turns at frames
where the pilot turned. `wr` = wrong-way %.

| recipe | heldout_expert net (wr) | heldout_other net (wr) | heldout own net | hover preds |
|---|---|---|---|---|
| **ftr3_exp2_e4** | **47.5** (0.0) | 60.5 (**3.5**) | 65.2 ⚠ | **0%** |
| ftr3_exp3_e4 | 47.7 (0.1) | 60.2 (3.6) | 62.0 ⚠ | 0% |
| ftall_exp2_e9 (r3 recipe from mnv3_all) | **50.8** (0.8) | 61.4 (3.2) | 53.9 | 0% |
| r3 pick (alldata_s21) | 40.9 (3.3) | 59.8 (5.8) | 73.2 SEEN | 5-10% |
| r3 held-out runs (s0, s2) | 43.8 (0.4) | 61.6 (4.8) | 59.1 | 5% |

⚠ The ftr3 runs start from the r3 pick, which was trained on own 8 19 30 41, so their own-heldout number is
optimistic. ftall started from `mnv3_all` (never saw them) and is honest.

Seed spread is small: ftr3_exp2 expert 46.7-48.3, other wr 2.8-4.1, own 63.8-66.0.

Against the plan's criteria:
1. Expert cases: every recipe beats the r3 pick's 40.9 clearly (+6.6 to +9.9, all 4 seeds).
2. Other-team wrong-way: all three are **below** the held-out r3 runs (3.2-3.6 vs 4.8): no out-of-team damage.
3. Own held-out: ftall_exp2_e9 is 5.2 points below the held-out r3 runs → fails (learned the expert cases, lost
   some of r3's ordinary flying). ftr3_exp2 / exp3 pass (with the caveat above).
4. Hover: 0% for every r10 model (r3: 5% ordinary, 10% expert frames). No turn collapse.

ftr3_exp2 beats ftr3_exp3 on own held-out (+3.2) and other-team net, with the same expert score → ×2 wins. It also
holds better under every perturbation (dark, bright, hue, channel swap, static, scanline: `benchmark/report.md`);
under scanline all r10 models beat the r3 pick on both the expert (41-44 vs 31) and other-team sets (47-50 vs 44);
under hue they beat it on expert (46-49 vs 38) but trail it on other-team (55-58 vs 60).

## All-data finals (seeds 20, 21: `exp2_all`, saw everything incl. expert 52 / 65)

| model | heldout_other net (wr) | expert net | own net | hover |
|---|---|---|---|---|
| `alldata_s21` | 58.6 (**3.1**) | 55.4 SEEN | 70.4 SEEN | 0% |
| `alldata_s20` | 59.2 (4.4) | 62.4 SEEN | 70.2 SEEN | 0% |
| held-out `s2` | 62.6 (2.8) | 47.9 | 66.0 ⚠ | 0% |
| r3 pick | 59.8 (5.8) | 40.9 | 73.2 SEEN | 5-10% |

(`benchmark_alldata/`; the benchmark's SEEN column shows `?` for heldout_expert, but the all-data runs did train on it.)

## Copied to `models/`
- `r10__ftr3_exp2_e4_alldata_s21.pt`: **fly first** (lowest other-team wrong-way of the two finals).
- `r10__ftr3_exp2_e4_alldata_s20.pt`: second all-data seed.
- `r10__ftr3_exp2_e4_s2.pt`: best held-out run (expert 52 / 65 never seen).

Offline only; none flown. Fly per the plan's hand-off, alternating with the r3 pick (failure layouts first: tight
2-gap H4, sloping walls, box-hover layout; then 3-4 layouts r3 passes + low light):

    python ai_outputs/fly_policy.py --ckpt models/r10__ftr3_exp2_e4_alldata_s21.pt --group 3 --camera 0 --smooth 0.7 --land-distance 3.15 --max-time 35 --record

Watch for: r10 never predicts hover, so it may commit harder in front of the box (good for the dithering case);
land distance is unchanged from r3.
