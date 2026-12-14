# Round r14 plan (Dec 14 2026, Zenbook RTX 4070, queue until 21:30)

## Where r12 stands (held-out, 4 seeds, mean all7 net correct turns)
r12 `scr_b21t3_e12` 56.8 vs r3 50.0, r8 53.1. It wins on own / other team / expert and under perturbation,
but trails r8 in the third team's room (all7 56.3 vs 61.0, clean 52.7 vs 60.6). r13 (mobilenet_v3_large,
resnet18) did not help: more capacity memorized the training rooms (`training_results/r13/SUMMARY.md`).

## Diagnosis (r12 bench details, third room, clean, flight settings)
| model | pred fwd+right (pilot 13.2%) | recall fwd+right | pred fwd+left (pilot 17.7%) |
|---|---|---|---|
| r12 scr_b21t3 s0-s2 | 8.7-9.7% | 27-30% | 33-34% |
| r12 kd_b22t3 s0 (r3+r8 distilled) | 12.8% | 42% | 32% |
| r8 s0 / s1 | 15-16.5% | 41-49% | 30-33% |
| r3 s0 | 18.0% | 45% | 24% |

r12 under-calls forward-right in that room (r8 and the distilled run don't). Distillation from r3 + r8 fixed it in
r12 (third all7 +3), but was run on expert x2 data, which r12 found worse than expert x1. Not tried yet: distillation on
the winning expert x1 data.

## Recipes (one change each from r12's winner; mnv3_all init, 12 ep, lr 1e-4, `--aug both`, ls 0.2)
| recipe | change | why |
|---|---|---|
| `kd_b21t3_e12` | + distill r3 s0 + r8 s1 (w 0.5) | **main bet**: the fix above on the right data |
| `kdr8_b21t3_e12` | + distill r8 only | the third-room teacher alone |
| `hw_b21t3_e12` | hover class kept in the loss | the one r3 / r8 setting r10-r12 dropped (masked in flight anyway) |
| `scr_b21t5_e12` | third room x5 (was x3) | more weight on the weak room |
| `scr_b21t3_e18` | 18 epochs | r6: longer training helped out-of-team |

## Ensembles and soups first (`bench_ens`, `python ai_outputs/r12_table.py training_results/r14/bench_ens`)
| model (one network unless "+") | own all7 | other | third | expert | mean all7 |
|---|---|---|---|---|---|
| **soup of r12's 4 seeds** (weights averaged) | **60.6** | **65.4** | 58.7 | **50.2** | **58.7** |
| soup of r12 4 seeds + r12 kd_b22t3 4 seeds | 60.1 | 64.4 | **59.3** | 49.2 | 58.3 |
| r12 single seeds (mean of 4) | 58.8 | 64.0 | 56.3 | 48.1 | 56.8 |
| ensemble of r12's 4 seeds (4 networks) | 58.9 | 64.0 | 56.5 | 48.4 | 57.0 |
| r12 s3 + mobilenet_v3_large s3 | 57.5 | 66.3 | 54.2 | 53.1 | 57.8 |
| r12 s3 + r8 | 58.9 | 60.7 | 60.8 | 46.3 | 56.7 |

The 4-seed soup beats every one of its members (56.6-57.4) and the 4-network ensemble, on all four sets, at zero cost
(one mnv3-small, 8 ms). Its clean own score (60.0) also passes r3 (59.1). Only the third room still trails r8 (58.7 vs
61.0). Saved as `models/r14__soup_r12x4.pt` (held-out seeds only, saw no test trial): flyable now.
(r3's soups on Dec 12 were seed noise; r12's seeds share mnv3_all init + 12 epochs at low lr, so they stay in one basin.)

## Phases (`ai_outputs/r14_queue.py`, restarted 09:36 with the soup phases)
1. Seeds 0, 1 of each recipe -> `bench1` (with r12's 4 seeds, r3, r8 re-scored in the same run).
2. Top 2 -> seeds 2, 3; if both beat r12 and don't both distill, also their combination (4 seeds) -> `bench2`.
3. Soup each phase-2 recipe's 4 seeds; compare with r12's soup -> `bench_soup`; the best soup's recipe wins.
4. All-data finals of the winner, seeds 20-23 (>= 2, more while the 21:30 deadline allows) -> soup -> `bench_final`
   -> `models/r14__<recipe>_alldata_soupN.pt` (fly) + `models/r14__soup_<recipe>_ho4.pt` (held-out soup).

## Success
Soup mean all7 > r12's soup (58.7) AND third-room all7 closer to r8's 61 without losing > 1 point on own / other / expert.
If nothing beats r12, r12 stays the pick and the summary says so.
