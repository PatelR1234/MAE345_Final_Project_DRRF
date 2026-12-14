# Round r14 (Dec 14 2026, 09:36-16:44, Zenbook RTX 4070): results

Plan: `PLAN.md`. Queue: `ai_outputs/r14_queue.py` (22 runs). Tables: `python ai_outputs/r12_table.py training_results/r14/bench1
training_results/r14/bench2 --recipes`, `... bench_soup`, `... bench_final`, `... bench_ens`. Metric as r12 (held-out sets,
flight settings, mean all7 = net correct turns over clean + 6 perturbations).

## Result: the weight soup is the best offline; in flight it tied r12, so r12 stays the pick
No new recipe beat r12's; the offline gain of the day is the **weight soup** (one mnv3-small, 8 ms, nothing else changes).
The team's Dec 14 flight evaluation (`flight_logs/eval_2026-12-14.csv`, `models/README.md`), flown while this round trained:
held-out soup `r14__soup_r12x4.pt` and r12 both 6 of 7 clean on layouts 1-8, no landing misses, both hit a pole on layout 7.
So the +1.9 offline gain is not visible in ~8 flights each. Next to A/B against r12: `models/r14__scr_b21t3_e12_alldata_soup4.pt`.

### Held-out soups (4 seeds each, weights averaged) vs single seeds
| model | own clean / all7 | other clean / all7 | third clean / all7 | expert clean / all7 | mean all7 |
|---|---|---|---|---|---|
| **soup r12 recipe** (`models/r14__soup_r12x4.pt`) | **60.0** / **60.6** | 70.9 / 65.4 | 55.7 / 58.7 | 51.2 / 50.2 | **58.7** |
| soup hw (hover kept in the loss) | 58.6 / 59.9 | 71.0 / 65.5 | 56.2 / 58.5 | 53.7 / 50.6 | 58.7 |
| soup kdr8 (distill r8) | 58.6 / 59.9 | 68.0 / 63.8 | 56.9 / **60.3** | 48.8 / 47.7 | 57.9 |
| soup hw + kdr8 | 58.6 / 60.0 | 67.8 / 63.8 | 57.2 / 60.1 | 48.8 / 48.2 | 58.0 |
| r12 recipe, single seed (mean of 4) | 57.4 / 58.8 | 69.0 / 64.0 | 52.7 / 56.3 | 49.6 / 48.1 | 56.8 |
| r3 (2 seeds) | 59.1 / 58.5 | 61.6 / 56.8 | 45.4 / 45.4 | 43.8 / 39.4 | 50.0 |
| r8 (2 seeds) | 57.7 / 56.6 | 60.4 / 55.2 | **60.6 / 61.0** | 44.2 / 39.6 | 53.1 |

- The r12 soup now beats r3 AND r8 on clean + all7 on own, other and expert, and beats r3 everywhere. **Only gap left:
  third room vs r8, −4.9 clean / −2.3 all7** (was −7.9 / −4.7 for single r12 seeds).
- Distilling from r8 closes most of that gap (third 60.3 vs 61.0) but costs 1.6 on the other team and 2.5 on expert,
  so it loses overall (plan's rule: no loss > 1 elsewhere).

### Single-seed recipe screen (`bench1` + `bench2`; 4 seeds for the top 2, 2 for the rest)
| recipe | mean all7 | note |
|---|---|---|
| hw_b21t3_e12 | **58.0** (4) | best single seeds, but its soup only ties r12's soup; predicts hover on 43-61% of frames before the flight mask |
| hw + kdr8 | 57.6 (4) | |
| r12 scr_b21t3_e12 (baseline) | 56.8 (4) | |
| kdr8_b21t3_e12 | 56.7 (4) | third 58.9 (r12 56.3) |
| kd_b21t3_e12 (r3 + r8 teachers) | 56.6 (2) | third 58.8 |
| scr_b21t3_e18 (18 epochs) | 55.9 (2) | third 52.2: longer = worse in the third room |
| scr_b21t5_e12 (third room x5) | 55.8 (2) | third 54.5: more third-room copies did NOT help it |

Hover kept in the loss (hw): with the mask, every decision is made between the 5 flight actions on what is left after
43-61% of frames have hover on top; it scores well offline, but its soup only ties, so the 0%-hover r12 recipe stays (fewer near-tie decisions in flight).

### All-data finals (`bench_final`; own / third / expert are SEEN, the other team's set is never trained on)
| model | other team (fair) clean / all7 | own all7 (seen) | third all7 (seen) |
|---|---|---|---|
| **`r14__scr_b21t3_e12_alldata_soup4`** | **68.2 / 65.7** | 77.7 | 73.1 |
| its 4 members (s20-s23) | 64.4-67.4 / 62.0-64.8 | 76.6-77.1 | 69.8-70.4 |
| soup of r12's 2 all-data seeds | 67.6 / 64.8 | 77.6 | 73.4 |
| r12 all-data s20 (yesterday's fly pick) | 64.8 / 62.9 | 76.6 | 70.4 |
| r3 pick / r8 | 59.8 / 55.5, 61.5 / 56.5 | | |

The soup's gain shows up on the one fair set for all-data models too: +2.8 all7 over r12's fly pick on the other team.
Training is deterministic: r14's all-data s20 / s21 are bit-identical to r12's.

## Models
- `models/r14__scr_b21t3_e12_alldata_soup4.pt`: not flown; A/B against r12 (same command, `--stall-land 2.8 --hysteresis 0.1` as in the eval).
- `models/r14__soup_r12x4.pt`: held-out soup (never saw a test trial); flown Dec 14 (#1 in the eval), tied r12.

## Next, if more is needed
Flight, not offline score, is now the bottleneck: layout 7 (sideways moves next to poles) is the shared failure, and offline
gains of 2 points don't show in a handful of flights. Next training should add the layout-7 expert demo(s) (`imitation_data/trial_72`
and more like it) to r12's recipe, then soup; offline, a kdr8 soup at distill weight 0.25 is the remaining third-room idea.
