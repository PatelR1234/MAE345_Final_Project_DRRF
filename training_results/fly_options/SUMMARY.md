# fly_policy.py `--stall-land` and `--hysteresis`: offline tests (Dec 13 2026, Zenbook)

Task from `ai_outputs/TRAINING_PLAN_asuszenbook.md` ("Task for the Zenbook"). Both options are **off by default**:
without them, flying is exactly as before. Tests: `ai_outputs/fly_options_offline.py` (`stall`, `hyst`).
Raw output: `stall_2.8.json`, `hysteresis.json`.

## `--stall-land 2.8` (with defaults `--stall-dx 0.05 --stall-time 3`)
Lands where it is once forward travel (from the policy start, same as `--land-distance`) is >= 2.8 m and it grew
by < 5 cm over the last 3 s. Stop reason: `stalled near the box at x.xx m`.

Replayed on all 44 Dec 13 flights (logged positions): it fires on 5, all of them flights that dithered at the box.

| run | model | real end | `--stall-land 2.8` lands at | saved |
|---|---|---|---|---|
| `run_20261213_180351` | r8 | 37.3 s, x 3.14, y +0.32 (18.7 s past 2.8 m) | **23.3 s, x 3.07, y −0.02** | 14.0 s |
| `run_20261213_164213` | r3 | time limit 35 s at 2.96 m, y −0.44 (H14 wall) | 26.6 s, x 2.97, y −0.28 | 8.3 s |
| `run_20261213_161949` | r3 | 27.1 s, x 3.14, y −0.49 (11 s past 2.8) | 20.6 s, x 3.08, y −0.60 | 6.5 s |
| `run_20261213_170451` | r3 | 33.0 s, x 3.15, y +0.01 (10 s past 2.8) | 27.3 s, x 3.11, y +0.06 | 5.7 s |
| `run_20261213_160751` | r3 | 25.4 s, x 3.15 | 24.6 s, x 3.13 | 0.8 s |

- **Not triggered** on the clean flights `run_20261213_175340` and `run_20261213_173341`, or on any other flight.
- **`run_20261213_175713`** (named in the plan) does not trigger, and shouldn't. Its 16 s hesitation was near the
  start (0.4-0.57 m). Past 2.8 m it kept creeping forward at ~5 cm/s and reached 3.15 m in 5 s.
- It lands the drone where it stalled, so it only helps when the stall happens over the box. At 2.8 m every
  stall above was 2.97-3.13 m, i.e. in the box on this course. 164213 stalled at 2.96 m, about 0.5 ft short.
- Not tested here: the closed-loop effect (a flight that would later have made it to 3.15 m lands at 3.0 m instead).

## `--hysteresis M`
In `PolicyRunner`, after the EMA and the mask: if the last command moved sideways and the argmax picks the other
side, it keeps the best same-side-or-forward action unless the other side beats it by more than M. Forward and
same-side choices are never blocked. `--commit` is unchanged.

Run through `PolicyRunner`'s real decision code (EMA 0.7, flight mask, reset per trial). Flips = left<->right
on consecutive steps per 100 steps. Net = same-way − wrong-way at pilot turns.

| model | set | M=0 | 0.05 | 0.1 | 0.15 | 0.2 |
|---|---|---|---|---|---|---|
| r3 pick | Dec 10 flight frames, flips/100 | 1.18 | 0.72 | **0.46** | 0.36 | 0.26 |
| r3 pick | heldout_other net (wrong) | 59.6 (5.8) | 59.8 (5.6) | 57.2 (6.8) | 55.0 (7.9) | 54.5 (8.1) |
| r3 pick | heldout_expert net | 41.3 | 41.3 | 41.3 | 41.3 | 41.3 |
| r3 pick | heldout net | 73.2 | 73.2 | 73.2 | 73.2 | 73.2 |
| r8 pick | Dec 10 flight frames, flips/100 | 1.02 | 0.72 | **0.56** | 0.36 | 0.36 |
| r8 pick | heldout_other net (wrong) | 61.5 (4.6) | 62.0 (4.2) | 61.8 (4.4) | 60.5 (5.0) | 59.8 (5.4) |
| r8 pick | heldout_expert net | 45.9 | 45.9 | 45.9 | 45.9 | 45.9 |

- **On demo frames the EMA already removes almost all flips** (0-0.56 per 100). The flip-flopping seen in flight
  (19 L/R flips in some Dec 13 runs) is closed-loop: the drone's own sideways motion changes the view. Replay
  can't reproduce that. The Dec 10 flight frames are the closest proxy here; the Dec 13 frames are not on the Zenbook.
- On the Dec 10 flight frames, M = 0.1 cuts flips by 61% (r3) and 45% (r8). M = 0.15 cuts them by 65-70%.
- Agreement with the pilot:
  - Ours and the expert demos: unchanged at every M.
  - Other team: r8 stays within 1 point up to 0.15.
  - r3: −2.4 net at 0.1 and −4.6 at 0.15, as it gets more wrong-way turns. Their pilot sometimes reverses on purpose.
- **Suggested:** `--hysteresis 0.1` for r8. For r3, 0.05-0.1: 0.05 costs nothing offline and still cuts flips by 39%.

## Mac flight test (decides)
Same model with and without each option, alternating, on a layout that made it hover at the box and on the tight 2-gap:

    python ai_outputs/fly_policy.py --ckpt models/r8__ft_comb1thr_e9_rob_ls2_s1.pt --group 3 --camera 0 --smooth 0.7 --land-distance 3.15 --max-time 50 --stall-land 2.8 --hysteresis 0.1 --record
