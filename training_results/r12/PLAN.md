# Round r12 plan (Dec 13-14 2026 overnight, Zenbook): one model that beats r3 AND r8 on every test set

Runs unattended: `python ai_outputs/r12_queue.py` (started 23:15, log `queue.log`, done ~04:30).

## What the data says (r3-r11 benchmarks + `ensembles/`)
Test sets: own held-out demos (8 19 30 41), the other team's held-out trials, the third room's held-out trials,
expert held-out 52 / 65. All numbers are net correct turns, flight settings. "all7" = mean over clean + 6 perturbations.

| model | own | other | third | expert | mean all7 |
|---|---|---|---|---|---|
| r3 held-out run s0 | **59.0** | **62.2** | 44.4 | 43.8 | 49.7 |
| r8 s1 (flown 8/10) | 58.8 | 61.5 | **62.4** | 45.9 | 53.9 |
| r11 a (ftr8 + expert ×2 + `both`) | 56.1 | 61.4 | 53.6 | 49.2 | 53.5 |
| r11 d (mnv3_all, 12 ep, `both`) | 54.1 | 59.9 | 55.6 | **49.6** | **54.2** |

1. **Each set is won by the model whose training data weights it most.** r8 has the third room (×1 of 86 trials)
   and wins it. r11 diluted it (11 of 136) and fell 62 → 54. r11 also lost own-demo agreement (own ×1 against
   expert ×2). Fix: **rebalance**: staff + own ×2 + expert ×2 + third room ×3 (`b22t3`, 195 trials).
2. **Expert ×2 and `--aug both` work.** Expert net 44-46 → ~50. Red/blue swap on our demos −5 → 0.
3. **r3 and r8 are not robust either.** On the other team's and the expert demos they lose 6-9.5 under bright
   light / hue. r11 d is the most robust overall, so the from-scratch 12-epoch `both` recipe is the base.
4. **Averaging models barely helps** (`ensembles/`): r3 + r8 = 52.5 all7 vs r8 53.9, and adding r11 doesn't beat
   r11 d. So no inference-time ensemble. Distilling from r3 + r8 is tested as a recipe: the teacher sees the clean
   frame and the student the augmented one, which carries r3 / r8's own-demo and third-room skill over to corrupted
   frames. Its value is unproven, so it's one of 5 recipes, not the default.
5. Keep from r10/r11: `--no-hover-weight` (hover is masked in flight; with weights it reached 37% in r7),
   label smoothing 0.2, mnv3 crop 110, no other-team data (every round with it flew worse).

## Recipes (phase 1: seeds 0, 1)
| recipe | init | data | epochs | distill |
|---|---|---|---|---|
| `scr_b22t3_e12` | mnv3_all, lr 1e-4 | staff + own ×2 + expert ×2 + third ×3 | 12 | - |
| `scr_b21t3_e12` | mnv3_all | same, expert ×1 | 12 | - |
| `kd_b22t3_e12` | mnv3_all | b22t3 | 12 | r3 s0 + r8 s1, weight 0.5 |
| `ftr8_b22t3_e5` | r8 s1, lr 5e-5 | b22t3 | 5 | - |
| `ftr8kd_b22t3_e5` | r8 s1 | b22t3 | 5 | r3 s0 + r8 s1, weight 0.5 |

All runs: `--aug both --no-hover-weight --label-smoothing 0.2`. Screening teachers are held-out runs, so no test
trial leaks in through the teacher.

- **Phase 2:** seeds 2, 3 of the top 2 recipes. Score = mean over the 4 sets of all7 (clean + robustness weighted
  equally across own / other / third / expert); recipes ranked by the mean over 4 seeds.
- **Phase 3:** all-data finals of the winner (seeds 20, 21; nothing held out, third ×3 of all 17 trials; teachers
  r3 pick + r8). Benchmark vs the r3 pick, r8, r11 finals. Copy the finals + best held-out run to
  `models/r12__*.pt`.
- **Success:** clean and all7 ≥ both r3 and r8 on every set, held-out runs, mean over seeds.
  If no recipe gets there, the summary says which set it misses and by how much.
