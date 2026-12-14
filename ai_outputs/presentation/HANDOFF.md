# Handoff: MAE 345 demo-day slides (for another Claude)

Written Dec 14 2026. You are picking up work on a 4-5 slide technical presentation for a university robotics
course project. Read this whole file before changing the deck. If you can't see the repo, ask the user to attach
`slides.tex`, `slides.pdf`, and (if a figure must change) `make_figures.py` from `ai_outputs/presentation/`.

## 1. The project in one paragraph

Team DRRF (the user plus teammate Raj (Rajan Patel); put real names on the title slide, see section 6) trained a
**behavior-cloning policy** that flies a **Crazyflie 2.1 Brushless** quadrotor through a course of poles using
**only its analog FPV camera** (640x480, 20 Hz). The drone takes off, flies forward past the poles, and lands near a
goal box. **Grading (per the user): full credit = getting all the way through in x (forward, past every pole);
landing in the box is a nice bonus, not required.** Pole contact probably costs points. Demo day = 2 normal flights,
1 under a lighting change, 1 with different-coloured poles, plus 4-5 slides on: model, data, training, what we tried
and how the final model flies (course README, section 8).

## 2. Files

All in the git repo `PatelR1234/MAE345_Final_Project_DRRF`, folder `ai_outputs/presentation/`:
- `slides.tex`: LaTeX **beamer**, 16:9, default theme with custom colours (`ink` navy, `accent` green, `warn` red;
  macros `\good{}` green bold, `\bad{}` red bold). Title slide + 5 content slides.
- `slides.pdf`: the compiled deck (6 pages). Committed in `610ea2c`.
- `make_figures.py`: makes `fig_paths.pdf` (top-down flight paths from `flight_logs/run_*/data_log.json`) and
  `fig_replay.pdf` (bar chart, hard-coded numbers). Constant `THROUGH = 2.5` (m forward) defines "made it through".
- `fig_paths.pdf`, `fig_replay.pdf`: the figures used in the deck.

**Building** (user's Windows laptop, MiKTeX installed; plain `python` is not on PATH, use the conda env):

    cd ai_outputs/presentation
    C:/Users/fcram/anaconda3/envs/mae345/python.exe make_figures.py          # only if figures change
    "C:\Users\fcram\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe" slides.tex   # run TWICE (page numbers)

Then delete the byproducts (`.aux .log .nav .out .snm .toc`). Without the repo: Overleaf compiles it as-is
(upload `slides.tex` + the two `fig_*.pdf`).

**Layout lessons learned:** beamer resets the font size inside `itemize`/`enumerate`, so a size command placed
after `\begin{itemize}` does nothing; put `\footnotesize` etc. on the column *before* the list. Check
`pdflatex` output for `Overfull \vbox` (slide too tall, text cut off) and `Overfull \hbox` > ~5pt (too wide), then
look at the PDF: several slides are near full.

## 3. What each slide says now (and where the numbers come from)

**Title slide.** Tagline: final model got through the course on 28 / 33 test flights, 20+ layouts, low light
included (21 also in the box).

**Slide 2, Model.** TikZ pipeline: FPV frame 640x480 -> crop top 110 rows, resize 144x256, ImageNet norm ->
MobileNetV3-Small (ImageNet-pretrained) -> 1x1 conv + **3x4 spatial grid pool** -> MLP, 6-way softmax -> action mask
+ EMA 0.7 smoothing -> argmax -> 0.2 m/s velocity command. Points: actions = forward, left, right, forward-left,
forward-right (hover masked in flight); classification beat regression in flight (regression steered weakly, max
|vy| 0.15 m/s, missed the box by 0.6 m); spatial pool vs global average pool 89% vs 39% val on a synthetic test
(global pooling discards where the pole is); 1.17 M params, 4.8 MB; **13.7 ms/frame on a laptop CPU (p95 18.8 ms)**
vs a 50 ms budget; same preprocessing function in training and flight; image only (no position state, can't memorize
layouts); ResNet-18 slower (27-50 ms) and 4 pts worse.

**Slide 3, Data.** Table: staff demos 38 (13,733 steps, several pilots); **our demos 41 (15,103 steps)**;
failure-case demos 27 (11,794 steps, greyed: "next round", NOT in the final model r3). Why we needed our demos:
the staff-only model got through our first course 7/7 but landed in the box only 2/7; replaying the misses, the box
was always in view and P(toward box) was 0.2-0.3 but forward (0.5-0.6) won the argmax. How flown: same keys as in
flight (w/a/d + diagonals, no yaw/hover), one style (curve around poles while moving forward), starts within
+-0.15 m of centre, land over the box. Cleaning: dropped 2 incomplete demos, 2,447 mid-flight hover steps, 31
backward-key steps; crop 110 rows; mirror augmentation flips vy; 4 demos held out for model selection.

**Slide 4, Training.** Final recipe **r3** = fine-tune the staff-only model (`mnv3_all`) on staff + own demos:
cross-entropy, label smoothing 0.2, sqrt inverse-frequency class weights; AdamW lr 1e-4 (backbone x0.3), weight
decay 1e-4, dropout 0.3, cosine schedule, batch 64; 9 epochs, ~36 s/epoch on an RTX 4070; mirror + "robust"
augmentation (brightness, gamma, white balance, hue, shadows, blur, noise, analog static, lens distortion, tilt).
Checkpoint picking: (1) score 4 held-out own demos clean + under 7 corruptions, (2) replay the real missed flights,
(3) A/B test flights, then retrain the winner on all data. Chart (`fig_replay.pdf`): replay of the Dec 10 missed
flights, share of final-approach frames steering toward the box: staff-only 9.5%, Mac fine-tune 92.2%, r3 95.4%,
r4 95.8%; caption notes it can't rank models (r4 tops it and flew worse).

**Slide 5, What we tried (350+ training runs on three laptops).** Table rows: regression vs classification (+2.8
pts offline, flew worse); ResNet-18 / small CNN / label shift / class weights / regularization (worse or no gain);
EMA smoothing (+0.6 pts, less dithering, kept 0.7); from scratch vs fine-tune, own demos x1/x3/x5 (box-aim vs
pole-avoidance trade-off, fine-tune x1 best); stronger aug + consistency loss r4 (slightly better offline, worse in
flight: 3/9 in box, 3 pole contacts); 15 epochs r6 (better offline, stuck twice where r3 got through); other groups'
demos r5/r7/r8 (no better in flight; found a hover-bias bug); synthetic demos, model soups, SWA, cutout,
distillation (seed noise). **Lesson:** no offline test picked the best flier (another team's demos separated r3 from
r4, wrong-way turns 8.7% vs 13.2%, but rated r6 above r3 and r6 got stuck); head-to-head test flights decided.
**This row about r8 is now out of date: see section 4.**

**Slide 6, In flight.** Figure: top-down paths, left = staff-only Dec 10 (7 flights, 1 layout), right = all 33 r3
flights Dec 12-13 (20+ layouts); green = through + in box, blue = through outside box, red = stuck; green band =
x >= 2.5 m. Table (through = >= 2.5 m forward):

| model | flights | through | in box | pole contact |
|---|---|---|---|---|
| staff only (Dec 10) | 7 | 7 | 2 | 0 |
| r4 (Dec 12) | 9 | 7 | 3 | 3 |
| r6 (Dec 13) | 5 | 2 | 1 | 0 |
| r5, r7, other (Dec 13) | 5 | 2 | 2 | 3 |
| **r3, final (Dec 12-13)** | **33** | **28** | **21** | 6 |

Bullets: handles low light (2/2 through), an offset + yawed start, slaloms, a V slot, a tight pole cluster; fails
like every model on two equal narrow gaps, sloping pole walls, sideways moves into unseen poles, dithering before
the box; next = 27 expert demos of these cases. Footnote: EMA 0.7, land 3.15 m, 35 s limit.

## 4. Newer results NOT in the deck yet (Raj's pushes, Dec 13 evening - Dec 14)

- **r8 flew 10 flights on Dec 13 evening: 9 through, 8 in the box, 1 pole contact** (same >= 2.5 m rule). r8 =
  r3's recipe plus 11 demos a third group recorded in another room (`models/r8__ft_comb1thr_e9_rob_ls2_s1.pt`).
  It **passed 2 layouts r3 failed** (the right-sloping pole wall where r3, r6, r7 got stuck; a start layout where it
  committed to one side at once), with fewer pure sideways moves and fewer left/right flips. Failures: stuck near the
  start on a low 3.72 V battery (same layout passed at 4.13 V); one landed 5 ft right.
  **Team's current call: r3 and r8 are the two to fly** (`--smooth 0.7 --land-distance 3.15 --max-time 50`).
- r8 caveats: not yet flown in low light or with re-coloured poles; offline it loses 4-5 pts on re-coloured /
  red-blue-swapped frames (r3: 1-3) because its augmentation dropped RGB permutation. That's the demo-day risk for
  the coloured-pole flight.
- Both r3 and r8 share 2 weaknesses: left/right oscillation over the box at 3.0-3.1 m (up to 16 s), and pole hits on
  pure sideways moves (the camera can't see beside the drone).
- New optional flight flags (off by default, tested offline only): `--stall-land X` (land when stalled near the
  box) and `--hysteresis M` (left/right tie-break; M 0.1 cut L/R flips 45-61% on Dec 10 frames).
- **Offline-only rounds, none flown yet:**
  - r10: r3 fine-tuned on the 27 expert failure-case demos (held-out expert net 47.5 vs r3 40.9).
  - r11: r8 + expert demos + `--aug both` (restores colour robustness); no recipe passed every gate.
  - **r12** (`models/r12__scr_b21t3_e12_alldata_s20.pt`): best offline so far, mean net 56.8 vs r3 50.0 / r8 53.1,
    but 4.7 below r8 on the third room. Next to fly against r8.
  - r13: bigger backbones (MobileNetV3-Large, ResNet-18) on r12's data scored lower (53.6 / 52.3); MobileNetV3-Small
    stays. r14: averaged weights of r12's 4 seeds ("soup") scored 58.7.
- Raj keeps pushing; always `git pull` and read `CLAUDE.md` + `models/README.md` (the "Flight results" and newest
  round sections) and `flight_logs/FLIGHTS.md` before updating numbers.

**Likely slide updates** (confirm with the user first; the deck is the user's call):
1. Slide 6 / title: add r8's row (10 flights, 9 through, 8 in box, 1 contact) and decide whether the final model
   is r3, r8, or "r3 and r8". If the team flies r12 / r14 before demo day, add those results.
2. Slide 5: change "Other groups' demos (r5, r7, r8): no better in flight" — r8 (third room's demos) **did** help in
   flight; r5/r7 (another team's demos) didn't. Possibly add a row for r12/r13 (bigger backbones worse).
3. Slide 3: if r8 becomes the final model, the third group's 11 demos are part of its training data.
4. To regenerate the tally: count flights in `flight_logs/flights.csv` (skip empty results and "INVALID"/"no
   takeoff"), through = `x_travelled >= 2.5`, in box = "GOAL" in `result`, contact = regex
   `\bhit (a|the|\d)|clipped|touched|bumped|hit pole` on `result + miss`.

## 5. Accuracy rules (things that were checked; don't drift)

- Only claim what the logs and results files show. Flight counts come from `flight_logs/flights.csv`; every number
  in section 3 was verified against the repo on Dec 13.
- The staff-only model did get through all 7 Dec 10 flights (one layout, landing set at 2.6 m): don't claim it
  failed the course; its weakness was aiming for the box.
- Replay test (slide 4) is open loop on old frames: it shows models start steering toward the box, not where they
  land, and it could not rank models.
- Held-out-demo scores are optimistic (same session as training). Flights decided the pick.
- "20+ layouts" = 6+ distinct Dec 12 layouts + 17 Dec 13 layouts flown by r3 (from the notes).
- "350+ training runs" = sum of the queues in `training_results/` up to r7 (now more with r8-r14).
- No lighting-change or recoloured-pole result exists for r8; for r3 only low light (2/2 through).

## 6. Open to-dos

- **Author line** on the title slide still says "Team DRRF": ask the user for the names (`\author{}` in `slides.tex`).
- Incorporate section 4 (r8 etc.) after asking the user which model the team will fly on demo day.
- Keep to 4-5 content slides (currently 5 + title). Backup slides after `\appendix` are fine if wanted.
- After edits: rebuild, check the PDF visually, then commit + push only if the user asks (the repo is shared with
  Raj, who pushes often: `git pull` first).
