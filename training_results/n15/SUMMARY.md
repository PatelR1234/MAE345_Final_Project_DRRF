# Overnight Dec 15 2026 (03:41-06:15, Zenbook RTX 4070): refining the flight pick #18

The starting point is the Dec 14-15 systematic evaluation pick: #18 = `models/l7__r12_ft_e3.pt --side-to-diag 0.45`, ok on all 8 layouts.
The goal was to keep its behaviour, add the X / wall fix that the xw retrain gets (xw flew 2.71, one hit each), and
lose no robustness.

## New tool: `ai_outputs/flight_bench.py`, the exact flight decision rule offline
It runs `fly_policy.PolicyRunner`'s own `__call__` frame by frame over held-out demos: action mask, EMA 0.7,
`--side-to-diag`, `--hysteresis 0.1`. The network outputs are computed once in GPU batches. The older
evaluate_policies / ensemble_eval model only the mask and the EMA.
- **Metrics on demos:** net (same - wrong turns), wrong-way, blind (pure sideways where the pilot didn't), slide.
- **`--flights`:** replays the logged real flights that have frames (the 14 Dec 10 runs, ~3,600 frames, the
  only ones on this laptop). It gives toward-box net on the final straight of known-side misses, % pure sideways
  and L/R flips.
- **Artificial scenarios:** the 13 synthetic held-out sets (6 unseen corruptions: flare, fog, jpeg, pixelate,
  stripes, tint; plus dark, bright, recolor, blur/static, distort, low contrast, warm shadow). They are re-renders
  of our held-out demos 8 19 30 41, which every all-data model has seen, so use them only to compare robustness
  between models.
- `ai_outputs/n15_eval.sh` runs both groups; `ai_outputs/n15_table.py` makes the tables.

**Check against the flights:** side-to-diag 0.45 raises net by 3-5 on every set for every model (`fb_flown/`). That
matches the flight jump from plain r12 (2.0) to #18 (3.0). The Dec 10 flight replay can't rank models: every one
steers toward the box on 93-97% of final-straight frames. 0.45 cuts pure sideways from ~25% to ~9% of real flight frames.

**Finding on the flown models (`fb_flown_art/`):** the X / wall retrains lose robustness. On the hard window-stripes
shadow set: xw__r12 54.9 and walls__r12 53.9, vs l7__r12 72.2. Artificial mean: 79.3 / 76.8 vs 81.1 (all at 0.45).

## Recipe search (fine-tune l7__r12, held-out X 82 / wall 76 / recovery 90; flight settings with 0.45)
`ai_outputs/n15_queue.py`. Full table: `table_ho.md`.

| recipe (seeds) | xw net | xw wrong-way | other team net | artificial mean | stripes |
|---|---|---|---|---|---|
| l7__r12 (start, #18) | 63.5 | 9.0 | 67.4 | 81.1 | 72.2 |
| x4 = xw recipe (3) | 65.7 | 3.9 | 68.4 | 78.6 | 61.2 |
| **x2 (3)** | **65.6** | **3.2** | 67.1 | 80.1 | 66.1 |
| x2 soup of 3 | 65.4 | 3.2 | 67.5 | 80.5 | 67.4 |
| x1 (2) | 64.1 | 4.0 | 67.2 | 81.1 | 69.8 |
| x8 (1) | 66.6 | 3.1 | 66.7 | 75.9 | 51.1 |
| x4, 2 ep, lr 3e-5 | 64.5 | 4.3 | 68.0 | 80.0 | 60.6 |
| x4, 5 ep | 64.2 | 4.3 | 66.0 | 78.7 | 57.1 |
| x2 + `--aug both2` (hard shadows etc., 2) | 64.9 | 4.4 | 64.9 | 78.2 | 49.2 |
| x2 + distill from l7__r12, w 0.5 / 1.0 | 62.8 / 64.6 | 9.9 / 10.3 | 68.1 / 68.7 | 80.0 / 80.0 | 67.0 / 71.0 |
| WiSE: l7__r12 / xw blend 0.3 / 0.5 / 0.7 | 63.0 / 63.1 / 65.3 | 9.4 / 9.8 / 5.4 | ~67 | 80.7 / 80.1 / 79.4 | 72.0 / 68.0 / 64.4 |

- More copies of the new demos means more stripes loss, for the same wall fix. x2 is the sweet spot; x1 fixes a
  little less.
- `--aug both2` (`train.py`'s new choice: both + robust2's hard shadows) made stripes worse, as robust2 did in r4.
- Distillation from l7__r12 keeps its robustness but also its wrong wall end. A WiSE blend trades the two along a line.
- Stripes varies by ±5 across seeds (x1 all-data seeds 58 / 66), so x1 vs x2 is within noise. x4 / x8 is clearly worse.

## All-data models (`table_all.md`, `all_x2_seen/`; the xw sets are seen here)
x2 recipe on every demo, seeds 0-3, plus a 4-seed soup:

| model (0.45) | other team | artificial mean | stripes | own held-out | expert | third room | flights side % |
|---|---|---|---|---|---|---|---|
| l7__r12 (#18) | 67.4 | 81.1 | 72.2 | 81.7 | 72.6 | 79.7 | 9.4 |
| **n15__x2_soup4** | 66.9 | 80.7 | 65.8 | 82.1 | 71.4 | 78.7 | 9.0 |
| n15__x2_e3_s2 | 65.8 | 80.3 | 67.4 | 81.4 | 70.3 | 78.3 | 9.1 |
| xw__r12 (#20) | 66.6 | 79.3 | 54.9 | 81.6 | 68.7 | 78.4 | 8.9 |

(Own / expert / third are in every model's training data here: they only check for regressions.)

Added at 06:10-06:36 (`all_x2b/`): seeds 4-7 and an 8-seed soup. The single seeds vary a lot on stripes (57-67; other
team 65-68), and soup8 = soup4 (other 66.5, artificial 80.5, stripes 64.4, wall wrong-way 2.8). A 0.25 / 0.75 blend of
l7__r12 with the held-out x2 soup gives back half the wall fix (wrong-way 6.5) for stripes 69. So fly the 4-seed soup
(steadier than any single seed); 27 is only a backup.

## side-to-diag for the new soup (`s2d_sweep/`)
Offline the score rises steadily from 0 to 0.6, as it does for l7__r12. In flight, 0.6+ failed the 5-wide wall, which
these sets barely contain. **Keep 0.45.**

## Fly (not flown)
`eval_loop.py` **26 = `models/n15__x2_soup4.pt --side-to-diag 0.45`** and 27 = `n15__x2_e3_s2.pt --side-to-diag 0.45`.
Fly 26 against #18 on the 5-wide wall and the X first (where l7__r12 picks the wrong wall end 9% of frames offline),
then the left sloping diagonal (the hardest layout). Offline gain is mainly on walls. Elsewhere it ties #18 or is up to
1 point lower, and soups have tied their members in flight before. Keep #18 unless 26 is at least as clean.
