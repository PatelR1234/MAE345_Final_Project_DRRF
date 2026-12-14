# Round r12 (Dec 13-14 overnight, Zenbook RTX 4070): results

Plan: `PLAN.md`. Queue: `ai_outputs/r12_queue.py` (23:15 -> 04:06, 26 runs). Tables: `python ai_outputs/r12_table.py
training_results/r12/bench1 training_results/r12/bench2 [--recipes]` and `... training_results/r12/bench_final`.
Metric: net correct turns = same-way − wrong-way, flight settings (mask + EMA 0.7); all7 = mean over clean + 6
perturbations; "worst" = worst of dark / bright / hue / chswap minus clean.

## Winner: `scr_b21t3_e12`
mnv3_all -> 12 epochs lr 1e-4, `--aug both --no-hover-weight --label-smoothing 0.2`, on staff + own ×2 + expert ×1 + third
room ×3 (`train_data/b21t3`). Chosen on mean all7 over 4 seeds (56.8; runner-up `kd_b22t3_e12`, the 2-teacher
distillation from r3 + r8 with expert ×2, 56.4).

### Held-out runs, mean over seeds (r3 = s0, s2; r8 = s0, s1)

| recipe (seeds) | own clean / all7 | other clean / all7 | third clean / all7 | expert clean / all7 | mean all7 |
|---|---|---|---|---|---|
| **r12 scr_b21t3_e12** (4) | 57.4 / **58.8** | **69.0 / 64.0** | 52.7 / 56.3 | **49.6 / 48.1** | **56.8** |
| r12 kd_b22t3_e12 (4) | 56.3 / 57.8 | 65.5 / 62.3 | 56.8 / 57.7 | 48.8 / 47.7 | 56.4 |
| r12 scr_b22t3_e12 (2) | 53.7 / 56.4 | 68.8 / 63.1 | 53.2 / 54.7 | 47.3 / 47.4 | 55.4 |
| r12 ftr8_b22t3_e5 (2) | 55.4 / 57.2 | 65.6 / 61.2 | 54.1 / 56.1 | 48.8 / 47.0 | 55.4 |
| r12 ftr8kd_b22t3_e5 (2) | 55.5 / 56.1 | 64.8 / 59.5 | 57.0 / 57.6 | 47.5 / 44.1 | 54.3 |
| r3 (flown 7/8) | **59.1** / 58.5 | 61.6 / 56.8 | 45.4 / 45.4 | 43.8 / 39.4 | 50.0 |
| r8 (flown 8/10) | 57.7 / 56.6 | 60.4 / 55.2 | **60.6 / 61.0** | 44.2 / 39.6 | 53.1 |
| r11 ftall (1) | 54.1 / 54.7 | 59.9 / 58.7 | 55.6 / 54.2 | 49.6 / 49.1 | 54.2 |

Every one of the 4 winner seeds scores 56.6-57.4 mean all7 (r3 49.7 / 50.4, r8 52.3 / 53.9): the gain is not seed noise.

### Against the success criterion (clean and all7 ≥ both r3 and r8 on every set): **not fully met**
- Beats both on: other team (+7.4 clean, +7.2 all7), expert cases (+5.4 clean, +8.5 all7), own all7, mean all7 (+6.8 vs r3,
  +3.7 vs r8). Wrong-way: lower on other (1.5% vs 4.5-4.8%) and third (5.3% vs 6.1-8.7%), same within 0.3 on own / expert.
- **Robustness is the big gain**: worst-perturbation drop on other −5.7 (r8 −8.2), expert −5.1 (r3 −7.9); on own and third
  it is ~0 or positive (r3 / r8 −2.7 to −5.4). This is what `--aug both` + 0% hover buys.
- **Short of r8 on the third room: −7.9 clean, −4.7 all7** (beats r3 there by +7 / +11). The distilled runner-up narrows
  that (third 56.8 / 57.7, −3.3 all7) at −1.7 on other. No r12 recipe reaches r8's 61 on the third room.
- Own clean −1.7 vs r3 (all7 +0.3): within seed spread (55.9-58.8).

### Other findings
- Expert ×1 (b21t3) beat expert ×2 (b22t3) on own / other / expert alike: doubling the hard-case demos overweights them.
- Fine-tuning r8 (ftr8*) kept little of r8's third-room lead (56.1 vs 54.7 from mnv3_all on the same data) and lost on other / expert.
- Distillation from r3 + r8 helps the third room (+1.4 to +3 all7) and robustness, costs on other; ~1.25× run time.
- Inference-time ensembles of r3 + r8 were checked first (`ensembles/`): 52.5 mean all7, below r8 alone, so not used.

## Models copied to `models/`
| file | trained on | note |
|---|---|---|
| `r12__scr_b21t3_e12_alldata_s20.pt` | b21t3 + all held-out sets | **fly this one first vs r8** |
| `r12__scr_b21t3_e12_alldata_s21.pt` | same, other seed | backup |
| `r12__scr_b21t3_e12_s3.pt` | b21t3 only | best held-out seed (57.4), the honest benchmark model |

The `_alldata` scores in `bench_final` (own 77, third 70, expert 61-62) are SEEN data (the other team's set is never in training, so 62-63 there is fair), so they only show the training
worked. Compare with the r3 pick (own 72 seen) and r11 ftall alldata (65.1). Same architecture as r3 / r8 (mnv3-small,
~8 ms CPU), same flight command: `--smooth 0.7 --land-distance 3.15 --max-time 50 --record`.

## Flight-test focus
0%-hover models (r10, r11, r12) have not been flown yet. Watch the third-room-like layouts (r8's strength) and
the box approach; if it dithers at the box, try `--stall-land 2.8` / `--hysteresis 0.1` (`training_results/fly_options/`).
