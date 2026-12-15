# Walls / X-pattern quick retrain (Dec 14 2026, 22:45-23:35, Windows laptop CPU)

`ai_outputs/walls_quick.py`: r12 and r10 fine-tuned 2 epochs at lr 5e-5 from their own checkpoints on own demos 73-92
(X patterns / 5-wide walls) x3 + every other own demo 10..42 (trials 02-09 were skipped by a folder-name bug, since
fixed), cleaned like merge_demos. Held out: 76 79 85 90 (`train_data/heldout_walls`), short 86-88 dropped, own 8 19 30 41
(`train_data/heldout_own4`). ~19 min per model on CPU. No expert 44-72 / third-room / other-team frames on this laptop:
the retrain could not replay them, so check those sets on the Zenbook before trusting it everywhere.

Scores: `fly_options_offline.py hyst` (real PolicyRunner code, EMA 0.7, hysteresis 0.1); net = same-way - wrong-way
turns vs the pilot. D = `--side-to-diag`, P = `--side-penalty`. Pilots' pure sideways on the held-out wall demos: 0-20%.

| model | walls D=0 | walls D=0.45 | walls D=1 | wrong-way walls (D=0.45) | pure sideways (D=0) | own4 D=0.45 |
|---|---|---|---|---|---|---|
| **walls__r12_ft_e2** (new) | **64.5** | **65.9** | 68.5 | **1.3%** | 13.2% | 78.1 |
| walls__r10_ft_e2 (new) | 63.9 | 65.9 | 68.5 | 1.1% | 12.9% | 67.8 |
| r12 (alldata_s20) | 57.5 | 59.7 | 63.4 | 10.6% | 33.5% | 79.3 |
| l7__r12_ft_e3 | 58.4 | 61.0 | 64.8 | 10.4% | 33.9% | 82.3 |
| own__r11_ft_e3 | 57.9 | 60.4 | 64.5 | 10.4% | 34.5% | 70.8 |
| r11 | 52.0 | 55.7 | 59.0 | 13.0% | 35.2% | 67.2 |
| r10 | 53.1 | 52.6 | 53.7 | 14.1% | 36.0% | 75.1 |

Findings
- The new demos fix the wrong-way turns at walls (10-14% -> ~1%) and bring pure sideways down to the pilots' level
  (34% -> 13%). own4 (our older course) is unchanged for r12 (78.1 vs 79.3); r10's fine-tune lost 7 there.
- `--side-penalty` alone hurts (r12 walls 57.5 -> 54.0 at 0.2, 47.6 at 0.3): it moves probability to straight
  forward, i.e. into the wall. `--side-to-diag` keeps the dodge and helps every model; with it on, the penalty has no effect.
  Leave `--side-penalty` at 0.
- Offline D=1 scores highest, but Raj's flights (CLAUDE.md, Dec 14 evening) showed 0.8 / 1 (never pure sideways) fail the
  5-wide wall, which needs real sideways travel; offline can't see that. **Use D = 0.45.**
- Caveat: held-out wall demos are from the same session and layouts as the training ones (optimistic). Flights decide.

eval_loop numbers 23-25 (23 = walls r12 + side-to-diag 0.45, 24 = walls r10 + 0.45, 25 = walls r12 plain). Raj's GPU retrain on the
same demos (`training_results/xw/`, eval_loop 20-22, with expert / third-room data and an other-team check) is the stronger
candidate: fly it first; these are an independent cross-check / backup.
