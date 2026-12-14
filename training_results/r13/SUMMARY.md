# Round r13 (Dec 14, 04:07-08:16, Zenbook RTX 4070): other architectures on r12's data

Queue: `ai_outputs/r13_queue.py --deadline 08:45 --wait --no-kd` (started after r12 finished). Data = r12's winner
`train_data/b21t3` (staff + own x2 + expert x1 + third room x3), `--aug both --no-hover-weight --label-smoothing 0.2`,
15 epochs lr 3e-4 from ImageNet. Same metric as r12 (`training_results/r12/SUMMARY.md`). Tables:
`python ai_outputs/r12_table.py training_results/r13/benchA training_results/r13/benchC [--recipes]`.

## Result: **neither architecture beats r12**; mobilenet_v3_large about ties r8
Held-out runs, mean over seeds (mean all7 = net correct turns over clean + 6 perturbations):

| model (seeds) | own clean / all7 | other clean / all7 | third clean / all7 | expert clean / all7 | mean all7 |
|---|---|---|---|---|---|
| r13 mobilenet_v3_large (4) | 58.1 / 57.0 | 60.4 / 58.4 | 47.7 / 46.6 | 51.5 / **52.3** | 53.6 |
| r13 resnet18 (2) | 55.1 / 53.9 | 59.8 / 59.5 | 39.9 / 40.8 | **52.7 / 55.2** | 52.3 |
| **r12 scr_b21t3_e12** (4, mnv3-small) | 57.4 / 58.8 | **69.0 / 64.0** | 52.7 / 56.3 | 49.6 / 48.1 | **56.8** |
| r3 (2) | 59.1 / 58.5 | 61.6 / 56.8 | 45.4 / 45.4 | 43.8 / 39.4 | 50.0 |
| r8 (2) | 57.7 / 56.6 | 60.4 / 55.2 | **60.6 / 61.0** | 44.2 / 39.6 | 53.1 |

- Both bigger backbones are the best yet on the expert cases (+4 to +7 over r12, +13 to +16 over r3 / r8) and lose very
  little under perturbation (worst drop −0.2 to −2.6). But they are much weaker on the third room (−10 to −15 vs r12) and
  the other team (−5).
- mobilenet_v3_large seeds vary a lot: 50.8 / 53.5 / 53.9 / 56.1 (r12: 56.6-57.4). resnet18 = 51.6 / 53.0.
- The all-data versions fit their training sets far more than r12 (own 90 vs 77, third 79-81 vs 70, expert 74-79 vs 61-62,
  all SEEN) while scoring lower on the other team's demos, which is never in any r12 / r13 training set (51-55 vs r12's
  62-63): more capacity memorizes the 4 training rooms instead of generalizing. With ~200 demos, mnv3-small is enough.
- CPU latency (1 frame): mobilenet_v3_large 13.4 ms, resnet18 14.6 ms (mnv3-small 8.4 ms); budget 50 ms.

## Models copied to `models/` (backup only; fly r12 first)
- `r13__mnv3l_b21t3_e15_alldata_s20.pt`, `r13__mnv3l_b21t3_e15_alldata_s21.pt`: all data (s21 better on the other team).
- `r13__mnv3l_b21t3_e15_s0.pt`: held-out run.
Worth a flight only if r12 fails on the expert cases (equal narrow gaps, sloping pole walls, box approach).
