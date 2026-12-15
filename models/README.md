# Trained policies

Trained 2026-12-08/09 on the 38 staff demos (`il_dataset/`), CPU, mobilenet_v3_small backbone (the table below).
Mac models trained on staff + own demos: next section (`m3mac__*.pt`).
Full comparison of every run: `RESULTS.md`. Reaction-delay analysis: `shift_analysis.txt`.

| file | what | use |
|---|---|---|
| `mnv3_all_regress.pt` | regression, all 38 trials, 9 epochs | better offline (+2.8 pts same steering side), but **flew worse** on the real course (Dec 10): steered too gently, missed poles |
| `mnv3_all.pt` | classification, all 38 trials, 7 epochs | flew Dec 10 (`--smooth 0.7`): dodged every pole but never steered onto the box (`flight_logs/FLIGHTS.md`). The baseline for A/B flights |
| `mnv3.pt` | classification, 30 trials (8 held out), best epoch 6 | the one with honest held-out numbers (63.8% exact, 68.2% same side), for the slides |

The two `_all` models trained on every trial, so their val numbers are not held out.
About 20 ms per frame on a laptop CPU (budget 50 ms at 20 Hz).

## Flight results Dec 14 2026: r12 is the pick
The team flew `r12__scr_b21t3_e12_alldata_s20.pt`, `r10__ftr3_exp2_e4_alldata_s21.pt` and `r14__soup_r12x4.pt`
(the weight soup of r12's 4 seeds, best offline at 58.7): **r12 flew best so far**; r10 and the r14 soup were no better.
These flights were not recorded in `flight_logs/`, so there are no counts. Fly r12 with the r8 command.
The logged six-model evaluation below (same day) agrees: r12 had no landing misses and its one hit was on layout 7,
which every model but r11 hit first time.

## Final project demo, Dec 15 2026: 3 of 3 runs, 100%

Flown with eval #18 = `models/l7__r12_ft_e3.pt` and `--smooth 0.7 --land-distance 3.15 --max-time 50 --stall-land 2.8
--hysteresis 0.1 --side-to-diag 0.45`. Log `flight_logs/eval_2026-12-15.csv` (17 flights, 10:05-11:27):
- Warm-up on the final configuration: 18, 20, 21, 22, 25 all ok; #18 then ok in medium light, ok after one miss in the dark.
- Graded runs and practice on the final course ("final configu act", "final iter 1", "final iter 2"): #18 ok on all 8
  logged flights; the 3 graded demo runs all succeeded (100%, as reported by Raj).
- #18's record across the Dec 14-15 evaluation and the final day: 21 of 22 logged flights ok (the one miss in the dark).

## Systematic evaluation Dec 14-15 2026 (23:54-02:49): pick = #18, `l7__r12_ft_e3.pt --side-to-diag 0.45`

Log `flight_logs/eval_2026-12-14_layouts.csv` (eval_loop with layout + result codes; table: `s` in the loop).
Points per flight ok 3 / miss 2 / hit 1 / fail 0. Layouts: A slalom, B X pattern, 5-wide wall, layout 7, left sloping
diagonal line, two equal gaps, inverted V, tight X (last 3 flown only by the leaders). All with stall-land 2.8,
hysteresis 0.1.

| eval # | model + option | mean | flights | not ok |
|---|---|---|---|---|
| **18** | **l7__r12_ft_e3 + side-to-diag 0.45** | **3.00** | 9 | **none: ok on all 8 layouts** |
| 22 | xw__r10_ft_e3 | 2.71 | 7 | hit: left diagonal |
| 21 | xw__r11_ft_e3 | 2.71 | 7 | hit: slalom |
| 20 | xw__r12_ft_e3 | 2.71 | 7 | hit: X |
| 25 | walls__r12_ft_e2 | 2.67 | 12 | hits: 1st try on inverted V and tight X (then ok, ok) |
| 16 | r11 + side-to-diag 0.45 | 2.67 | 6 | hit: left diagonal |
| 19 | l7__r12 + 0.47 | 2.50 | 8 | hits: wall, left diagonal |
| 2 | r12 (plain) | 2.00 | 6 | fail: X, fail: left diagonal |
| 12-15, 17, 23, 24 | other side options | 1.0-2.2 | | 0.4 and 0.8 both fail somewhere (X or wall) |

- The left sloping diagonal line is the hardest layout: only 18, 20, 21 and 25 passed it (one flight each).
- side-to-diag 0.45 turned plain r12 / l7 r12 (fails the X and the diagonal) into the only perfect record; 0.4 and 0.8 / 1
  each fail one of X / wall, as on Dec 14 evening.
- The xw retrains (20-22) need no side option and are close behind: the backup. One flight per layout: a single hit
  separates 18 from them, so treat the ranking as strong but not final.

## Evaluation Dec 14 2026: six policies, layouts 1-8, all with stall-land + hysteresis

Log: `flight_logs/eval_2026-12-14.csv` (one row per flight, result in the user's words), flown with
`ai_outputs/eval_loop.py` (no `--record`; options `--smooth 0.7 --land-distance 3.15 --max-time 50 --stall-land 2.8
--hysteresis 0.1`). Same layout flown by every model in turn; layout 5 low light; layout 7 the hardest (sideways moves
next to poles), flown in normal and then brighter light.

| # | model | first try on layouts 1-8: clean (in box, no hits) | pole hits | landing misses |
|---|---|---|---|---|
| 1 | `r14__soup_r12x4.pt` | 6 of 7 (1-6; 8 not flown) | layout 7 | none |
| 2 | `r12__scr_b21t3_e12_alldata_s20.pt` | 6 of 7 known (2-5, 8; layout 6 result unclear) | layout 7 (passed it on a retry in bright light) | none |
| 3 | `r10__ftr3_exp2_e4_alldata_s21.pt` | 6 of 8 | layout 7 | layout 5 (1 ft left, low light) |
| 4 | `r11__ftr8_exp2thr_both_e4_alldata_s21.pt` | 6 of 8 | layout 5 (pole blocking the box) | layout 3 |
| 5 | `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt` | 1 of 3 (only 1, 2, 7 flown) | layouts 1, 7 | none |
| 6 | `r8__ft_comb1thr_e9_rob_ls2_s1.pt` | 4 of 7 | layout 7 | layouts 3, 5 |

- Layout 7: #4 (r11) was the only model through on the first try (then 2 of 3 retries); every other model hit a pole on
  a sideways move. Expert demo `imitation_data/trial_72` was recorded there afterwards.
- The new models (#1-#4) beat r3 and r8; #1, #2 and #3 never missed the box on landing except #3 in low light.
- Stall-land fired on about half the flights (2.83-3.14 m) and every one of those still landed in or by the box; with it on,
  no flight hovered for long (most flights 17-24 s of policy time).
- A few result cells read "2" or "3": a model number typed at the result prompt; treat those flights as unrated.
- Early rows (11:23-11:41, layout D2) were flown through Claude before the eval loop existed.

## Flight results Dec 13 2026: r3 and r8 are the two to fly

Settings for both: `--smooth 0.7 --land-distance 3.15 --max-time 50 --record`. 3.0 landed 0.5 ft short every
time, and 35 s ran out twice on flights that finished.

    python ai_outputs/fly_policy.py --ckpt models/r8__ft_comb1thr_e9_rob_ls2_s1.pt --group 3 --camera 0 --smooth 0.7 --land-distance 3.15 --max-time 50 --record

| model | flights | in the box | failures |
|---|---|---|---|
| **r3** `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt` (at 3.15 m) | 15 | 10 (2 bumped a pole) + 2 at 0.25 ft short | 3 on sloping pole walls: stuck at 0.85 m / 2.65 m / 2.9 m (2 with a hit) |
| **r8** `r8__ft_comb1thr_e9_rob_ls2_s1.pt` (first flights) | 10 | 8 (1 hit on a sideways move, 1 at 1 ft left) | 1 stuck near the start on a 3.72 V battery (same layout passed at 4.13 V); 1 landed 5 ft right |
| r6 `r6__ft_comb1_e15_rob_ls2_alldata_s20.pt` | 5 | 1 + 1 at 0.5 ft short | stuck twice on a layout r3 passed, stuck on the right wall |
| r5 `r5__ft_oth1own2_e9_r2c_alldata_s20.pt` | 3 | 2 (1 hit) | stuck on the tight 2-gap layout |
| r7 `r7__ft_othown2_e9_rob_ls2_s0.pt` | 1 | 0 | stuck on the right wall (left/right tie, hit) |
| `mnv3_combined.pt` | 1 | 0 | stuck on the tight 2-gap layout |
| r3 twin `..._alldata_s20` | 1 | 1 | - |

- **r8 passed 2 layouts r3 failed**: the right-sloping pole wall (r3, r6, r7 all stuck there) and a start layout
  where it committed to one side at once. It also flies with fewer pure sideways moves and fewer left/right flips.
- **Both still share 2 weaknesses:** a left/right oscillation over the box at 3.0-3.1 m (up to 16 s, may then land
  1 ft off centre), and pole hits on pure sideways moves (the camera can't see beside the drone).
- **Low light:** r3 flew 2 low-light layouts cleanly. r8 not yet tested in low light or with re-coloured poles.
  Offline, r8 loses 4-5 points on re-coloured / red-blue-swapped frames (r3: 1-3). That's the risk to check before
  demo day (`training_results/r8/benchmark`).
- Next training: round r10 (expert demos 44-71 on r3) is running. Round r11 (r8 + expert demos + colour aug)
  follows: `ai_outputs/TRAINING_PLAN_asuszenbook.md`.

## ✅ Flight-tested pick (Dec 12 2026): `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt`

**Fly this one.** Real-drone evaluation on Dec 12 (this Mac, radio group 3, camera 0), all flights in `flight_logs/FLIGHTS.md`:

    python ai_outputs/fly_policy.py --ckpt models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt --group 3 --camera 0 --smooth 0.7 --land-distance 3.0 --max-time 25 --record

| model | 5-pole layouts (6 different) | pole hits | other |
|---|---|---|---|
| **r3** `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt` | **7 goals / 8 flights** (2 dead centre / perfect) | **0** | 1 miss: drifted left looking for a gap into the side wall. 10-pole layout: 1 miss (short, 2 hits) |
| r4 `r4__ft_comb1_e9_rob2_cons_alldata_s20.pt` | 3 goals / 7 (+2 within 0.5-1 ft) | 2 | flies straighter and faster, but stalls / hits at a pole on the box's front edge; lands 0.5-1 ft short at 3.0 m. Original course: 1 goal / 2 |
| `mnv3_all.pt` (Dec 10, staff demos only) | - | - | never aims for the box (2 goals / ~10 on the Dec 10 course) |

r3 won on the layout r4 failed twice (pole at the centre of the box's front edge). Known weak spots: in front of the box
it can dither left/right (2 flights ran to the 25 s limit at 2.7-2.9 m, still in the box), and from some starts it
slides sideways a long way looking for a gap. `--land-distance 3.0` lands it centred on this course (2.7 was for Dec 10).
`--commit 1.0` (block the opposite side for 1 s after a sideways move) was tried once with r4: slowed the dithering,
didn't stop it; off by default. Fallbacks: r4, then `mnv3_all.pt`.

## Mac models (`m3mac__*.pt`): trained Dec 10-11 2026 on the M3 Pro MacBook (`mps`)

Overnight queue on this Mac (`ai_outputs/TRAINING_PLAN_m3mac.md`, `ai_outputs/training_queue.py --machine m3mac`).
Training data: 38 staff demos + 41 own demos (`imitation_data/`, this course). All of them: classification,
mobilenet_v3_small, crop 110, 6 actions (same setup as `mnv3_all.pt`, so same flight command, change `--ckpt`).
"ft" = fine-tuned from `mnv3_all.pt`; "scratch" = trained from ImageNet; "alldata" = also trained on the 4 held-out own
demos (8 19 30 41), so its held-out score is not fair. Full results: `training_results/m3mac/SUMMARY.md`.

Two columns of numbers:
- **held-out**: score on the 4 held-out own demos.
- **replay**: on the final straight of yesterday's real misses, % of frames steering toward the box. `mnv3_all.pt`
  scores 46.4 held-out and 9.5% replay.

| file | recipe | held-out | replay | use |
|---|---|---|---|---|
| `m3mac__ft_comb1_e6_alldata_s21.pt` | fine-tune, staff + all own, 6 epochs | (trained on it) | 92.2% | **Mac pick 1** |
| `m3mac__ft_comb1_e6_s11.pt` | fine-tune, staff + own, 6 epochs | 73.2 | 91.4% | **Mac pick 2** |
| `m3mac__scratch_comb1_e7_alldata_s20.pt` | from ImageNet, staff + all own, 7 epochs | (trained on it) | 89.7% | **Mac pick 3** (other model family) |
| `m3mac__ft_comb1_e6_alldata_s20.pt` | as pick 1, other seed | (trained on it) | 90.8% | spare |
| `m3mac__ft_comb1_e6_s29.pt` | as pick 2, other seed | 73.15 | 89.7% | spare |
| `m3mac__ft_comb1_e3_s12.pt` | fine-tune, staff + own, 3 epochs | 73.25 | 87.4% | spare |

Not flown yet. Watch for overshoot: they steer much more on the final straight than `mnv3_all.pt`.
## Windows-laptop models (Dec 11 2026, CPU): a cross-check of the Mac picks

Trained independently on the other laptop (`ai_outputs/own_demos_queue.py`, details `RESULTS_own_demos.md`), from
ImageNet, same data and merge (own N -> trial_{100+N}, hovers/backward dropped), both on every demo (`--train-all`).
Replay of the real misses (`replay_flights.py`, same test as the Mac table):

| file | recipe | replay | use |
|---|---|---|---|
| `mnv3_combined.pt` | from ImageNet, staff + all own, 5 epochs | 91.6% (goal runs 87%) | same tier as Mac pick 1 (92.2%): independent replicate, use if the Mac picks misbehave |
| `mnv3_own.pt` | from ImageNet, own demos only, 6 epochs | 96.0% (goal runs 85%) | steers the most, but on held-out own demos also when the pilot flew straight (fwd recall 0.63): risky near poles |

Both laptops agree: every staff + own model steers onto the box on ~90% of the missed flights' final-straight
frames (mnv3_all: 9.5%). Pick by flying, not by these numbers: they are within noise of each other.

## Zenbook models (`asuszenbook__*.pt`): Dec 11 2026, RTX 4070

`training_queue.py --machine asuszenbook` (44 runs, mostly from ImageNet on staff + own x1/x3/x5; results
`training_results/asuszenbook/SUMMARY.md`, `RESULTS.md` last section). steer_final rose from 31 to ~80 but pole
steering fell to 59-66 (mnv3_all 70), so none passed the queue's tolerance; these two were copied by hand.

| file | recipe | held-out | poles | steer_final | use |
|---|---|---|---|---|---|
| `asuszenbook__scratch_comb1_e7_s12.pt` | from ImageNet, staff + own x1, 7 epochs | 77.75 | 66.3 | 83.2 | best run of the 44 |
| `asuszenbook__ft_comb3_e3_s2.pt` | fine-tune, staff + own x3, 3 epochs | 73.45 | 66.8 | 76.0 | best pole steering of the 44 |

Same held-out test as the Mac's column (comparable: Mac pick 2 = 73.2). Replayed on the real misses: see the replay table below.

Round 2 (`--machine asuszenbook_r2`, 53 fine-tunes of `mnv3_all.pt`, `training_results/asuszenbook_r2/SUMMARY.md`):
same tier as the Mac picks (no recipe better beyond seed noise), copied by the queue:

| file | recipe | held-out | poles | steer_final |
|---|---|---|---|---|
| `asuszenbook_r2__ft_comb1_e10_s1.pt` | fine-tune, staff + own x1, 10 epochs | 73.35 | 67.8 | 74.7 |
| `asuszenbook_r2__ft_comb3_e3_lr5e-5_s1.pt` | fine-tune, staff + own x3, 3 epochs, lr 5e-5 | 72.95 | 67.2 | 75.3 |
| `asuszenbook_r2__ft_comb2_e3_s30.pt` | fine-tune, staff + own x2, 3 epochs | 72.8 | 67.4 | 74.3 |
| `asuszenbook_r2__ft_comb3_e3_lr5e-5_alldata_s20.pt`, `..._s21.pt` | as above, + the 4 held-out demos | (trained on it) | | |

## Own-data reinforcement (`own__*.pt`): Dec 14 2026 evening, not flown yet
The l7 models + 3 epochs with one extra copy of all 69 of our recorded demos (trials 2-72). Other team's demos (the only fair
set): **r11 +4.3** (`own__r11_ft_e3.pt`, best r11), r10 +1.6 (`own__r10_ft_e3.pt`); r12 no gain (keep `l7__r12_ft_e3.pt`);
r8 loses 6 in the third room (keep `l7__r8_ft_e3.pt`). Soups (`own__*_soup_l7own.pt`) no better. Details: `training_results/own/SUMMARY.md`.
Fly order: `l7__r12_ft_e3.pt` vs r12, then `own__r11_ft_e3.pt`, then `own__r10_ft_e3.pt` / `l7__r8_ft_e3.pt`.

## Layout-7 retrains (`l7__*.pt`): Dec 14 2026 evening, not flown yet
r12, r11, r10, r8 fine-tuned 3 epochs from their own checkpoints on their own data + expert demo `trial_72` (layout 7) x8.
No regression offline; on trial_72's frames r10 / r8 / r11 gain 4.6-9.2 net (r12 already at 82.8). Details:
`training_results/l7/SUMMARY.md`. A/B on layout 7: `l7__r12_ft_e3.pt` vs r12, then `l7__r11_ft_e3.pt`; also `l7__r10_ft_e3.pt`, `l7__r8_ft_e3.pt`.

## r14 models (`r14__*.pt`): Dec 14 2026, RTX 4070: weight soups of r12's recipe
Averaging 4 seeds' weights (one mnv3-small, 8 ms) beats every seed offline: held-out soup mean all7 58.7 vs r12 seeds 56.8,
r3 50.0, r8 53.1; third room still −2.3 vs r8. **In flight (Dec 14 eval above) the held-out soup tied r12** (6 of 7 each),
so r12 stays the pick. Details: `training_results/r14/SUMMARY.md`.
- `r14__soup_r12x4.pt`: held-out soup (saw no test trial), flown Dec 14 as #1.
- `r14__scr_b21t3_e12_alldata_soup4.pt`: r12's all-data seed s20 + 3 more seeds averaged, not flown. Other team (never trained
  on): 65.7 vs r12 pick 62.9. The next one to A/B against r12 (same command), e.g. on layout 7.

## r13 models (`r13__*.pt`): Dec 14 2026 morning, RTX 4070: mobilenet_v3_large on r12's data, backup only
Bigger backbone (13.4 ms CPU): best on the expert cases (52.3 vs r12 48.1) but weaker on the third room and other team;
mean all7 53.6 vs r12 56.8 (resnet18 52.3). Fly r12 first. Details: `training_results/r13/SUMMARY.md`.
- `r13__mnv3l_b21t3_e15_alldata_s21.pt` (better of the two all-data seeds), `..._alldata_s20.pt`, `r13__mnv3l_b21t3_e15_s0.pt` (held-out run).

## r12 models (`r12__*.pt`): Dec 14 2026 overnight, RTX 4070: best offline, and the flight pick (Dec 14)
Recipe: mnv3_all, 12 epochs, `--aug both --no-hover-weight`, staff + own x2 + expert x1 + third room x3. Held-out, 4 seeds:
mean all7 net 56.8 vs r3 50.0, r8 53.1; beats both on own (all7), other team (+7), expert cases (+8.5) and under every
perturbation; **still 4.7 below r8 on the third room**. Details: `training_results/r12/SUMMARY.md`.
- `r12__scr_b21t3_e12_alldata_s20.pt`: **fly first against r8** (same command as r8).
- `r12__scr_b21t3_e12_alldata_s21.pt`: backup seed. `r12__scr_b21t3_e12_s3.pt`: held-out run.

## r11 models (`r11__*.pt`): Dec 13 2026 night, RTX 4070: r8 + expert demos + `--aug both`, not flown yet

Staff + own + expert demos ×2 + the third room, `--aug both` (adds back the RGB permutation), `--no-hover-weight`.
No recipe passed every gate of the plan. All of them fix red/blue on our demos and reach expert net ~50 (r8 45.9),
but they lose 3.5-5 points under hue shifts on the other team's demos and 3-6 on our held-out demos.
Details: `training_results/r11/SUMMARY.md`.
- `r11__ftr8_exp2thr_both_e4_alldata_s21.pt`: **fly first against r8** (fine-tuned r8, 4 epochs).
- `r11__ftall_exp2thr_both_e12_alldata_s21.pt`: from mnv3_all, 12 epochs. Lowest other-team wrong-way (2.4%), passes the low-light gate.
- `r11__ftr8_exp2thr_both_e4_s3.pt`, `r11__ftall_exp2thr_both_e12_s0.pt`: held-out runs.

## r10 models (`r10__*.pt`): Dec 13 2026 evening, RTX 4070: r3 + expert demos of its failure cases, not flown yet

Fine-tune of the r3 pick (lr 5e-5, 4 epochs) on staff + own ×1 + expert demos 44-71 ×2, `--no-hover-weight`.
On the 2 held-out expert demos: net correct turns 47.5 (4-seed mean) vs r3 pick 40.9; other-team wrong-way 3.5% vs
4.8-5.8% for r3; 0% hover predictions (r3 5-10%). Details: `training_results/r10/SUMMARY.md`.
- `r10__ftr3_exp2_e4_alldata_s21.pt`: **fly first against r3** (all data, lowest other-team wrong-way 3.1%).
- `r10__ftr3_exp2_e4_alldata_s20.pt`: second all-data seed.
- `r10__ftr3_exp2_e4_s2.pt`: held-out run (never saw expert 52 / 65).

Until flown, r3 stays the pick. Same command as r3 (`--smooth 0.7 --land-distance 3.15 --max-time 35 --record`).

## r8 model (`r8__*.pt`): Dec 13 2026, RTX 4070: best of r8, not flown yet

`r8__ft_comb1thr_e9_rob_ls2_s1.pt`: the r3 recipe on staff + own + 11 demos a third group recorded in ANOTHER ROOM
(held-out run). +12-15 net turns on that room's unseen trials (62.4 vs ~47 for r3), level with r3 in our room (other
team 61.5 vs 62.2, own 58.8 vs 59.0); slightly weaker on re-coloured frames. Details: `training_results/r8/SUMMARY.md`.
Fly order unchanged until the r9 / all-data results.

## r7 model (`r7__*.pt`): Dec 13 2026, RTX 4070: best of r7, NOT recommended over r3 / r6

`r7__ft_othown2_e9_rob_ls2_s0.pt`: the r3 recipe on staff + own x2 + the other team's 52 trials (held-out run).
Best r7 recipe on both seeds (net same-minus-wrong turns: own held-out 63.4, other team 63.0), but it predicts
hover on ~36% of frames (a class-weight + label-smoothing bug, fixed by `train.py --no-hover-weight`), has lower
raw accuracy and is worse under perturbations, and the other team's data raised wrong-way on their own held-out
trials (6.5% vs 3.5-5.8% for r3 / r6). Details: `training_results/r7/SUMMARY.md`. Fly order unchanged.

## r6 models (`r6__*.pt`): Dec 13 2026, RTX 4070

The flight-tested r3 recipe trained 15 epochs instead of 9. On another team's demos (never trained on: the closest
offline stand-in for a new layout) they steer the wrong way around poles less often than the r3 pick (5.8% vs 9.5%;
r4, which flew worse, 13.4%), at the same score on our held-out demos (last section of `RESULTS.md`).
**Not flown yet: flight-test next to the r3 pick** (same command, swap `--ckpt`).

| file | data | other-team wrong-way | other-team pole agreement |
|---|---|---|---|
| `r6__ft_comb1_e15_rob_ls2_alldata_s20.pt` | staff + all own demos | 5.8% | 67.6 |
| `r6__ft_comb1_e15_rob_ls2_alldata_s21.pt` | same, other seed | 8.3% | 65.3 |
| `r6__ft_comb1_e15_rob_ls2_s0.pt`, `_s1.pt` | without the 4 held-out own demos | 5.6%, 7.9% | 68.8, 68.6 |
| (flown) `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt`, 7 / 8 goals | | 9.5% | 65.6 |

## r5 models (`r5__*.pt`): Dec 13 2026 overnight, RTX 4070

r4 recipe plus the other team's 58 usable demos (`all_traj.zip`; more pole layouts and colours). Slightly better than r4
on our held-out demos under corruptions (pole agreement under unseen corruptions 68 vs 66), same clean score; last section
of `RESULTS.md`. **Not flown yet**: fine-tuned from r4, which flew worse than r3 on Dec 12 (3 / 7 goals vs 7 / 8),
so the flight-tested r3 pick stays first; try r5 after it.

| file | recipe | total | clean | unseen | poles | unseen poles |
|---|---|---|---|---|---|---|
| `r5__ftr4_othown2_e4_r2c_alldata_s20.pt` | from r4 s13, + other team x1 + own x2, 4 ep, + all held-out demos | (trained on it) | | | | |
| `r5__ftr4_othown2_e4_r2c_s17.pt` | same, without the held-out demos | 75.75 | 76.15 | 74.39 | 71.2 | 68.4 |
| `r5__ftr4_othown2_e4_r2c_s20.pt` | same (best poles) | 75.81 | 76.95 | 74.2 | 72.1 | 69.1 |
| `r5__ft_oth1own2_e9_r2c_s1.pt` | from mnv3_all, staff + other x1 + own x2, 9 ep (best steer_final) | 75.73 | 76.45 | 74.01 | 67.8 | 66.6 |
| `_s26`, `_alldata_s21`, `ft_oth1own2_e9_r2c_s11`, `_s14`, `_alldata_s20`, `_alldata_s21` | other seeds | | | | | |

## r4 models (`r4__*.pt`): Dec 12 2026 afternoon, RTX 4070

Same fine-tune as r3 plus the v2 augmentation (motion blur, hard shadows, resolution drop, colour mixing) and a
consistency loss. They tie r3 on the clean held-out demos and hold pole steering better under corruptions no training
augmentation produces (r4 section of `RESULTS.md`). Flew 3 / 7 goals on Dec 12 (r3: 7 / 8).

| file | recipe | total | clean | unseen | poles | unseen poles |
|---|---|---|---|---|---|---|
| `r4__ft_comb1_e9_rob2_cons_alldata_s20.pt` | v2 aug + consistency, + the 4 held-out demos | (trained on it) | | | | |
| `r4__ft_comb1_e9_rob2_cons_s13.pt` | v2 aug + consistency | 75.08 | 76.6 | 72.96 | 70.5 | 66.6 |
| `r4__ft_comb1_e9_rob2_kdr3_s18.pt` | v2 aug + distilled from the best r3 model | 74.37 | 75.7 | 72.57 | 70.6 | 66.7 |
| `r4__ft_comb1_e9_rob2_cons_s10.pt`, `_s19.pt`, `_alldata_s21.pt` | as above (other seeds) | | | | | |

Replay of the Dec 10 real misses (`replay_flights.py`, run Dec 12 on the Mac; same test as the tables above and below,
all 28 models rerun together: every earlier number reproduced exactly):

| model | toward box | away | per miss (toward %) | goal-run steering |
|---|---|---|---|---|
| `r4__ft_comb1_e9_rob2_cons_alldata_s20.pt` | **95.8%** | 0% | 95 100 100 96 88 | 87% |
| `r4__ft_comb1_e9_rob2_cons_alldata_s21.pt` | 95.2% | 0% | 95 100 100 93 88 | 86% |
| `r4__ft_comb1_e9_rob2_cons_s13.pt` | 93.1% | 0% | 94 100 100 85 86 | 86% |
| `r4__ft_comb1_e9_rob2_cons_s10.pt` | 92.9% | 0% | 94 100 100 84 86 | 85% |
| `r4__ft_comb1_e9_rob2_cons_s19.pt` | 92.9% | 0% | 94 100 100 84 86 | 86% |
| `r4__ft_comb1_e9_rob2_kdr3_s18.pt` | 92.2% | 0% | 94 100 100 82 85 | 86% |

`r4__ft_comb1_e9_rob2_cons_alldata_s20.pt` is the top replay of all 28 models except `mnv3_own.pt` (96.0%, risky near
poles), and the most robust: it stays the first to fly. All 28 replays: r3 92-95%, Zenbook r1/r2 86-93%, Mac 87-92%,
`mnv3_combined` 91.6%, `mnv3_own` 96.0%, `mnv3` 29.0%, `mnv3_all` 9.5%. None steer away.

**Flight order (Dec 12):** 1. `r4__ft_comb1_e9_rob2_cons_alldata_s20.pt`, 2. `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt`,
3. `m3mac__ft_comb1_e6_alldata_s21.pt` (no robust aug, other recipe); fallback `mnv3_all.pt`. Watch for overshoot.

## Robust models (`r3__*.pt`): Dec 12 2026, RTX 4070

Fine-tunes of `mnv3_all.pt` on staff + own x1 demos, 9 epochs, with the lighting / contrast / colour / distortion
augmentation (`train.py --aug robust`). Scored on the held-out own demos clean and under 7 corruptions (last section of `RESULTS.md`).
For the lighting-change and recoloured-obstacle flights, these are the ones to try.

Replay of the Dec 10 real misses for the Zenbook and r3 models (`replay_flights.py`, run Dec 12 on the Windows laptop
that has the flight frames; same test as the Mac table above):

| model | toward box | away | per miss (toward %) | goal-run steering |
|---|---|---|---|---|
| `mnv3_all.pt` (reference) | 9.5% | 0% | 20 0 23 3 0 | 78% |
| `m3mac__ft_comb1_e6_alldata_s21.pt` (reference) | 92.2% | 0% | 95 91 100 93 82 | 83% |
| `asuszenbook__scratch_comb1_e7_s12.pt` | 86.1% | 0% | 93 95 100 59 84 | 86% |
| `asuszenbook__ft_comb3_e3_s2.pt` | 92.6% | 0% | 95 99 100 91 78 | 85% |
| `asuszenbook_r2__ft_comb1_e10_s1.pt` | 90.8% | 0% | 94 95 100 88 76 | 84% |
| `asuszenbook_r2__ft_comb2_e3_s30.pt` | 90.1% | 0% | 95 91 100 82 82 | 85% |
| `asuszenbook_r2__ft_comb3_e3_lr5e-5_s1.pt` | 92.2% | 0% | 95 95 100 91 81 | 84% |
| `asuszenbook_r2__ft_comb3_e3_lr5e-5_alldata_s20.pt` | 92.2% | 0% | 95 90 100 92 84 | 85% |
| `asuszenbook_r2__ft_comb3_e3_lr5e-5_alldata_s21.pt` | 93.3% | 0% | 95 91 100 95 85 | 85% |
| `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt` | **95.4%** | 0% | 95 100 100 93 89 | 85% |
| `r3__ft_comb1_e9_rob_ls2_alldata_s20.pt` | 95.0% | 0% | 95 100 100 93 87 | 85% |
| `r3__ft_comb1_e9_rob_ls2_s0.pt` | 94.1% | 0% | 95 100 100 91 85 | 86% |
| `r3__ft_comb1_e9_rob_ls2_s2.pt` | 93.1% | 0% | 95 100 100 86 84 | 85% |
| `r3__ft_comb1_e9_rob_s2.pt` | 92.2% | 0% | 95 100 100 82 84 | 85% |

Misses in order: left, short + left, slightly short + left, right, right. The r3 models score highest (93-95%) and
are the only ones at 100% on the short + left miss, which agrees with flying `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt` first.
`asuszenbook__scratch_comb1_e7_s12` (best held-out score) is the weakest here (59% on the first right miss).
Open loop and within a few points of each other: flights decide.

| file | recipe | combined | clean | robust | poles |
|---|---|---|---|---|---|
| `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt` | label smoothing 0.2, + the 4 held-out demos | (trained on it) | | | |
| `r3__ft_comb1_e9_rob_ls2_s2.pt` | label smoothing 0.2 | 75.02 | 75.65 | 74.38 | 70.8 |
| `r3__ft_comb1_e9_rob_s2.pt` | label smoothing 0.1 | 74.88 | 75.5 | 74.26 | 70.5 |
| `r3__ft_comb1_e9_rob_ls2_s0.pt` | label smoothing 0.2 | 74.89 | 75.35 | 74.43 | 68.7 |
| `r3__ft_comb1_e9_rob_ls2_alldata_s20.pt` | as `_s21` | (trained on it) | | | |

## Flying (from the repo root)

Easiest: the guided run-through (camera check -> dry run -> short test flight -> full course; Enter / s = skip / q = quit at each step). Close camera_test.ipynb first, only one program can use the camera.
```
python ai_outputs/run_through.py --camera <receiver index> --group <radio channel>
```
Or run each step yourself:

`il_dataset/` isn't needed to fly; pass `--land-distance` (otherwise read from the dataset as the staff demos'
mean, 3.09 m, which hit the net on our shorter Dec 10 course). The command used on Dec 10 (radio group 3, receiver = camera 0):

    python ai_outputs/fly_policy.py --ckpt models/mnv3_all.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record

To flight-test the Dec 11 retrained models, swap the `--ckpt` (numbers: last section of `RESULTS.md`):

    python ai_outputs/fly_policy.py --ckpt models/asuszenbook__scratch_comb1_e7_s12.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record
    python ai_outputs/fly_policy.py --ckpt models/asuszenbook__ft_comb3_e3_s2.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record

Dec 13 r6 model (r3 recipe, 15 epochs; fewest wrong-way moves on the other team's demos; not flown yet):

    python ai_outputs/fly_policy.py --ckpt models/r6__ft_comb1_e15_rob_ls2_alldata_s20.pt --group 3 --camera 0 --smooth 0.7 --land-distance 3.0 --max-time 25 --record

Dec 13 r5 models (+ the other team's demos; offline only, not flown yet):

    python ai_outputs/fly_policy.py --ckpt models/r5__ftr4_othown2_e4_r2c_alldata_s20.pt --group 3 --camera 0 --smooth 0.7 --land-distance 3.0 --max-time 25 --record
    python ai_outputs/fly_policy.py --ckpt models/r5__ftr4_othown2_e4_r2c_s17.pt --group 3 --camera 0 --smooth 0.7 --land-distance 3.0 --max-time 25 --record

Dec 12 afternoon r4 models (flew 3 / 7 on Dec 12):

    python ai_outputs/fly_policy.py --ckpt models/r4__ft_comb1_e9_rob2_cons_alldata_s20.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record
    python ai_outputs/fly_policy.py --ckpt models/r4__ft_comb1_e9_rob2_cons_s13.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record

Dec 12 morning robust models (lighting / colour / distortion augmentation):

    python ai_outputs/fly_policy.py --ckpt models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record
    python ai_outputs/fly_policy.py --ckpt models/r3__ft_comb1_e9_rob_ls2_s2.pt --group 3 --camera 0 --smooth 0.7 --land-distance 2.7 --max-time 25 --record

Add `--dry-run` (and drop `--group`) to test without the drone. Run from a Terminal with Input Monitoring +
Accessibility, or `esc` (motor cut) and `l` (land) don't work. Real-flight results and lessons: `flight_logs/FLIGHTS.md`, `CLAUDE.md`.

## X / wall retrain (Dec 14 night)
`xw__r12_ft_e3.pt`, `xw__r11_ft_e3.pt`, `xw__r10_ft_e3.pt`: the l7 r12 / own r11 / own r10 models + demos 73-92 x4 (X patterns,
5-wide walls, recovery). Offline on held-out demos they stop the blind sideways move in the X (50% -> 5%) and still slide along
walls, so fly them **without** `--side-to-diag`. Other-team scores unchanged. `eval_loop.py` 20 / 21 / 22. Details:
`training_results/xw/SUMMARY.md`. Not flown yet.
