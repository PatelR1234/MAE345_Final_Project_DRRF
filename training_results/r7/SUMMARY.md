# Round r7 (Dec 13 afternoon): the r3 recipe + the other team's demos

Recipe = r3's (fine-tune `mnv3_all.pt`, lr 1e-4, `--aug robust`, label smoothing 0.2; no robust2 / consistency,
which r6 found hurt out of team), on staff + own + the other team's 52 training trials (`all_traj.zip`;
held out 5 15 24 40 50 57, excluded 26 33). 2 seeds each, held-out runs (own 8 19 30 41 left out).
Script `batch1.sh`, logs in `logs/`. Benchmark: `ai_outputs/evaluate_policies.py` (`benchmark/report.md`),
new room: `third_room/` (a third group's 17 demos in another room, `raw_drone_recordings_trials_69-91.zip`).

| run | data | epochs |
| --- | --- | --- |
| ft_oth1_e9_rob_ls2 | staff + own x1 + other x1 (`train_data/oth_1`) | 9 |
| ft_othown2_e9_rob_ls2 | staff + own x2 + other x1 (`train_data/oth_own2`) | 9 |
| ft_oth1_e15_rob_ls2 | `oth_1` | 15 |

## Results (flight settings: action mask + EMA 0.7; net = same-way - wrong-way turn %, of pilot-turn frames)

| model | own held-out net | other team net (wrong-way) | new room net | raw acc own / other | predicts hover |
| --- | --- | --- | --- | --- | --- |
| **r7 ft_othown2_e9 s0 (best r7)** | 63.4 | 63.0 (6.5) | 47.9 | 44.0 / 45.5 | 36-37% |
| r7 ft_othown2_e9 s1 | 63.6 | 61.5 (8.2) | 48.0 | 43.9 / 43.8 | |
| r7 ft_oth1_e15 s0 | 63.4 | 61.1 (7.1) | 45.6 | 54.2 / 52.5 | 19-24% |
| r7 ft_oth1_e15 s1 | 61.6 | 60.5 (7.1) | 47.3 | 53.8 / 53.9 | |
| r7 ft_oth1_e9 s0 | 59.2 | 54.8 (10.8) | 47.9 | 51.2 / 50.7 | 23-26% |
| r7 ft_oth1_e9 s1 | 60.4 | 54.9 (10.8) | 47.1 | 52.0 / 52.0 | |
| r3 ft_comb1_e9 s0 (reference) | 59.0 | 62.2 (4.4) | 44.5 | 61.7 / 64.8 | 5% |
| r6 ft_comb1_e15 s0 (reference) | 60.0 | 64.0 (3.5) | ~45 | 60.8 / 64.5 | 5-7% |

(The other team's set is in-distribution for r7 and out-of-team for r3 / r6.)

**Best r7 model: `r7__ft_othown2_e9_rob_ls2_s0`** (copied to `models/`): best r7 recipe on both seeds,
+4 net on our own held-out demos over r3 / r6, level with them on the other team's trials.

**But no r7 model is recommended over r3 / r6 for flight**:
1. Training on the other team's demos did not make the policy agree more with their held-out flights: wrong-way
   6.5-10.8% vs 3.5-5.8% for r3 / r6, which never saw their data. Likely their pilot picks different routes
   around similar-looking poles, so their labels add route conflict, not better avoidance.
2. **Hover bias (a training bug, found here)**: r7 predicts hover on 19-37% of frames (r3 / r6: ~5%); the
   pilots almost never hovered (58 staff frames of 39-50k). Flight masks hover, so the drone still moves, but
   the pick falls to the weaker remaining classes: raw accuracy drops 8-20 points and every perturbation hurts
   more (analog scanline same-way turns 35-44 vs 45-51 for r3 / r6). Cause: `train.py`'s sqrt class weights
   give the near-empty hover class weight ~1/sqrt(frequency), which grows with the dataset (comb_1 9.9, oth_1
   12.6, oth_own2 14.3), and label smoothing 0.2 puts target mass on hover in EVERY frame, multiplied by that
   weight. The hover rate follows dataset size exactly (5% / 23% / 37%). r5 had it too (60% hover in the new room).
   Fix: `train.py --no-hover-weight` (weight 0 on the hover class; head unchanged so `--init` still works).

Fly order stays: r3 pick (flight-tested), then `r6__ft_comb1_e15_rob_ls2_alldata_s20`.
