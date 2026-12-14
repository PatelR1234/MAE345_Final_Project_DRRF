# Own-data reinforcement (Dec 14 2026, 17:36-18:00, Zenbook RTX 4070)

`ai_outputs/own_quick.py`: each layout-7 model (`models/l7__*_ft_e3.pt`) fine-tuned 3 more epochs at lr 5e-5 on its l7
training folder + one extra copy of every demo we recorded (`imitation_data` trials 2-72 except 56: 69 trials, 23,819 steps
after dropping mid-flight idle / backward steps), same aug / hover setting. 4-7 min per model, one at a time. Also a weight
soup of each model's l7 and own versions. Quick benchmark: clean / dark / hue, flight settings, net = same − wrong-way turns.

## Results
Every model has now trained on our own held-out demos, so the **other team's demos are the only fair test** (no model ever
trained on them); r8's third-room set is also still held out for the r8 line. "mean3" = mean of clean / dark / hue.

| line | original | l7 (+trial 72) | own (+all our demos) | soup l7 + own | pick |
|---|---|---|---|---|---|
| r12 other clean / mean3 | 64.8 / 63.8 | **65.8 / 64.8** | 64.8 / 63.1 | 65.8 / 64.2 | `l7__r12_ft_e3` |
| r11 other clean / mean3 | 60.8 / 58.7 | 61.4 / 59.0 | **65.9 / 63.3** | 64.5 / 61.4 | **`own__r11_ft_e3`** |
| r10 other clean / mean3 | 58.6 / 56.6 | 61.5 / 58.7 | **64.0 / 60.3** | 63.4 / 59.7 | `own__r10_ft_e3` |
| r8 other clean / mean3 | 61.5 / 60.5 | 63.4 / 61.6 | 64.5 / 61.7 | 64.6 / 62.3 | `l7__r8_ft_e3` |
| r8 third room clean (held out) | 62.4 | 61.9 | **55.6** | 58.6 | |
| trial 72 clean (seen after l7) | 77-83 | 82-83 | 79-81 | 82-83 | |

- **r11 gains most** from our demos: +4.3 mean3 on the other team over its l7 version (+4.6 over the original).
- **r12 does not gain**: its recipe already had own x2 + expert; the l7 version stays its best.
- **r8 loses its third-room strength** with more of our demos (62 -> 56 held-out), and its raw hover share jumped to 44-62%
  (it trains with the hover class; the flight mask removes it, but it squeezes the other 5 actions): keep `l7__r8_ft_e3`.
- r10 +1.6 mean3, still weak in the third room (~40, as always).
- Weight soups of l7 + own sit between the two, no better than the best one.

## Fly (layout 7 and the rest), with the Dec 14 eval command
1. `models/l7__r12_ft_e3.pt` vs r12 (the team's pick).
2. `models/own__r11_ft_e3.pt` (r11 = only model through layout 7 first try; now best offline of the r11 line).
3. `models/own__r10_ft_e3.pt`, `models/l7__r8_ft_e3.pt` if time.
The soups and the remaining own__ / l7__ files are kept for reference.
