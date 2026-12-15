# X-pattern / wall / recovery retrain (Dec 14 2026, 22:42-23:25)

`ai_outputs/xw_quick.py`. New own demos 73-92, sorted from their paths (86-88 dropped: they stop 1.45-2.11 m forward):

| type | trials | what the path shows |
|---|---|---|
| 5-wide wall | 73-78 | long pure sideways slide at x 0.4-0.85 m (73-76 to the right, 77-78 to the left) |
| X weave | 79-85 | diagonals, 0-11 % pure sideways |
| recovery / landing-zone poles | 89-92 | wide swing out, diagonal back onto the box |

Each start model fine-tuned 3 epochs, lr 5e-5, on its previous training folder + the new demos x4
(trial_2RRNN), `--aug` as before, `--no-hover-weight`. Two versions per model, trained side by side (~13 min a pair):
`*_ho_e3` holds out 76 (wall), 82 (X), 90 (recovery) = `train_data/heldout_xw`; `*_ft_e3` uses all 17 -> `models/xw__*`.

| tag | start checkpoint | base folder |
|---|---|---|
| r12 | models/l7__r12_ft_e3.pt | b21t3_all_l7 |
| r11 | models/own__r11_ft_e3.pt | exp2_thr_all_l7_own |
| r10 | models/own__r10_ft_e3.pt | exp2_all_l7_own |

## Sideways behaviour in flight mode (`ai_outputs/side_eval.py`, held-out 76 / 82 / 90, mask + EMA 0.7, no side option)

`blind` = pilot went forward / diagonal, policy flew pure sideways; `slide` = pilot slid pure sideways, policy did too;
`wrong` = policy steered the other way. Results in `side_eval.log` / `side_eval.json` (start models) and below.

| model | X 82: blind | X 82: agree | wall 76: slide | wall 76: wrong | recovery 90: blind |
|---|---|---|---|---|---|
| l7__r12_ft_e3 (old) | 49.1 | 44.4 | 59.4 | 23.6 | 38.6 |
| r11 original | 53.8 | 36.4 | 50.7 | 27.4 | 39.3 |
| own__r10_ft_e3 (old) | 50.2 | 42.5 | 60.9 | 19.8 | 35.9 |
| l7__r12 + side-to-diag 0.45 | 7.3 | 51.3 | 27.5 | 23.6 | 2.0 |
| **xw__r12_ho_e3** | **5.5** | **84.7** | **62.3** | **1.9** | 14.6 |
| **xw__r11_ho_e3** | **4.7** | **84.7** | **62.3** | **1.9** | 8.1 |
| **xw__r10_ho_e3** | **4.4** | **85.8** | **63.8** | **0.9** | 5.1 |

The new models fix the X (blind sideways 50 % -> 5 %) as well as side-to-diag 0.45 did, without losing the wall
slide (0.45 halves it), and pick the right end of the wall (wrong-way 20-27 % -> 1-2 %; no side option fixed that).
Adding 0.45 to the new models costs wall slide (62 -> 36-42) for ~nothing in the X: **fly them with no side option.**

## Net correct turns (flight mode, turn_same - wrong_way; clean / mean of clean, dark, hue), `bench/`

| model | held-out xw | other team (never trained on) | trial 72 (seen) |
|---|---|---|---|
| r12 original | 59.2 / 60.1 | 64.8 / 63.8 | 82.8 / 81.2 |
| l7__r12_ft_e3 | 60.4 / 62.6 | 65.8 / 64.8 | 82.8 / 82.4 |
| xw__r12_ho_e3 | 64.0 / 64.7 | 65.8 / 63.9 | 78.2 / 77.8 |
| xw__r12_ft_e3 | (seen) | 64.6 / 64.1 | 81.6 / 81.6 |
| r11 original | 53.2 / 55.1 | 60.8 / 58.7 | 77.0 / 76.2 |
| own__r11_ft_e3 | 61.3 / 61.0 | 65.9 / 63.3 | 80.5 / 81.2 |
| xw__r11_ho_e3 | 63.1 / 64.0 | 67.9 / 64.2 | 79.3 / 80.1 |
| xw__r11_ft_e3 | (seen) | 67.0 / 63.5 | 77.0 / 78.9 |
| own__r10_ft_e3 | 57.4 / 57.7 | 64.0 / 60.3 | 79.3 / 80.8 |
| xw__r10_ho_e3 | 61.9 / 64.4 | 63.5 / 61.0 | 81.6 / 80.5 |
| xw__r10_ft_e3 | (seen) | 66.1 / 63.5 | 80.5 / 79.7 |

No regression on the other team's demos (within ~1 point, r10 +3); trial 72 within ~1-3 points.
One held-out demo per type: indicative only.

## Fly
`eval_loop.py` numbers 20 = `xw__r12_ft_e3`, 21 = `xw__r11_ft_e3`, 22 = `xw__r10_ft_e3` (no side option).
Fly 20 and 21 on the X layout, the wall and a few normal layouts against 2 (r12) / 7 (l7 r12). Not flown yet.
Not covered by any demo: sloping pole lines, two equal gaps.
