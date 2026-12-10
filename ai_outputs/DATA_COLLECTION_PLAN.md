# Plan: collecting our own demos and testing the retrained policy

Goal: add demos flown on **our** course to the 38 staff demos, retrain, and show with numbers that it
flies better than the current model (`models/mnv3_all.pt`, classify, `--smooth 0.7 --land-distance 2.7`: it flew best
on Dec 10; it dodges poles but never aims for the box, because the staff demos don't show our goal).

## 0. Before recording: the policy flights so far

Done: `flight_logs/FLIGHTS.md` has all 17 Dec 10 flights with notes (2 goals; misses all on the final
straight). After every new policy flight annotate it with
`python ai_outputs/flight_summary.py --last --result ... --miss ... --note ...`. These are the "before" numbers
for the slides, and they show where to start the recovery demos.

**Success** = reaches the goal region without touching a pole and without a manual land / `esc`.

## 1. Recording setup (same every time)

```
python keyboard_control_IL.py --group 3 --camera 0 --crop 110
```
- **Trial number:** when it asks, start at **39** and count up (39, 40, ...). The staff demos are
  1-38, so the two sets can be merged without renaming anything.
- **`--crop 110`**, the crop the staff demos used.
- Run it from a **Terminal** with Input Monitoring + Accessibility (under Claude Code the keys don't work).
- Start with the drone's centre on turf, not the white tape (the flow sensor can't track tape).
- Camera mounted at the same angle as in the policy flights. Don't bend the mount between sessions.
- Fresh battery when the drone starts to sag (sagging changes how it flies). Expect ~4-5 demos per battery.
- The recorder takes off to 0.5 m and hovers 3 s, then starts recording, the same as `fly_policy.py`.

## 2. How to fly a demo (the model copies everything, mistakes included)

- **Only `w`, `a`, `d`, `w+a`, `w+d`.** The policy can only do forward, sideways and diagonals.
  Don't use `s` (back), `q`/`e` (yaw), `space`/`c` (up/down), and don't stop mid-course.
- **Decide early and be consistent.** Start moving sideways ~1 m before a pole, not at the last moment,
  and always pick the side with more room. If the same view sometimes means left and sometimes
  right, the model learns neither.
- **Smooth.** Hold keys rather than tapping them.
- **Fly to the box and press `l` over it** (= save and land): where you land is where the model learns to stop. Anything that goes wrong (touch, wobble,
  wrong key, late dodge): **`n` = discard**. A bad demo is worse than no demo.
- After each saved demo, glance at the `analyze_il_data.py` output that pops up (it runs automatically).

## 3. What to record (aim: ~30 kept demos, ~2 sessions)

| set | how many | what |
|---|---|---|
| Nominal | 15-20 | normal lighting. Vary the start: left / centre / right of the start line (~1/3 each). If you are allowed to move poles, use 2-3 layouts. |
| Recovery | 5-8 | start in the spots where the policy failed in step 0 (close to a pole, off-centre, angled toward a pole) and fly out of it cleanly. This teaches what it does wrong. |
| Lighting | 3-5 | the demo-day lighting change (lights dimmed / some off / lamp from the side). |
| Colors | 3-5 | the demo-day different-colored obstacles, if you can get them. |

**Hold out a test set and never train on it:** pick ~4 nominal + 1 lighting + 1 color demo now (spread over
start positions) and write their trial numbers here: `test = [ ]`. These give honest numbers for the slides.

Keep a session log (a shared sheet is fine):

| trial | set | layout | start | lighting | kept? | notes |
|---|---|---|---|---|---|---|
| 39 | nominal | A | left | normal | yes | |

## 4. Offline testing (no flying, ~10 min)

1. **Baseline:** score the current model on the held-out test demos:
   ```
   python ai_outputs/evaluate.py --ckpt models/mnv3_all.pt --data imitation_data --trials <test numbers> --smooth 0.7
   ```
   The main number is "same steering side": it was ~68% on the staff demos.
2. **Merge:** copy `il_dataset/trial_01..38` and our `imitation_data/trial_39...` into one folder, e.g.
   `il_combined/`. Move the test trials out of it so they can't leak into training.
3. **Retrain** (classification, the mode that flew best):
   ```
   python ai_outputs/train.py --data il_combined --arch mobilenet_v3_small --mode classify --train-all --epochs 7 --name mnv3_combined
   ```
   On the Mac: add `--device mps`, plugged in, under `caffeinate -i`.
   Check first without `--train-all` on staff + most own demos (test demos moved out), then train the final one.
4. **Compare** on the same test demos: run the same `evaluate.py` command with `--ckpt checkpoints/mnv3_combined.pt`.
   Better than the baseline = keep it. Add `--video` to see both models' choices drawn on the frames.

## 5. Flight testing (the numbers for demo day)

- Same layout, same start spots, alternate the models: old, new, old, new...
  At least **5 flights per model** on the nominal course, then 2-3 each with the lighting change and the colored obstacles.
- Use the guided script, or `fly_policy.py` directly with `--record`:
  ```
  python ai_outputs/run_through.py --camera 0 --group 3 --ckpt checkpoints/mnv3_combined.pt
  ```
- Annotate every flight with `flight_summary.py` (step 0). Report: success rate per model and condition, and where the failures happened.
- Fly the winner on demo day. Copy it to `models/` and add its numbers to `models/RESULTS.md`.

## Safety, every flight
`esc` = motors off; `l` = land (Terminal only, see step 1). Battery >= 3.9 V at rest (low battery = video static,
link loss). Mac plugged in (on battery it throttled to 121 ms/frame). Clear area, one person only watching the drone.
