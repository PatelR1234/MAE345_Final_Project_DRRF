# Quick layout-7 retrain (Dec 14 2026, 17:12-17:30, Zenbook RTX 4070)

`ai_outputs/l7_quick.py`: r12, r11, r10, r8 each fine-tuned **from its own checkpoint**, 3 epochs at lr 5e-5, on its own
training data + expert demo `imitation_data/trial_72` (layout 7: sideways moves right next to poles; 347 steps after
dropping mid-flight idle) x8 copies (~5% of samples), same aug / hover setting as the original. 3-5 min per model,
run one at a time (two jobs at once slowed each ~4x on this laptop). New models: `models/l7__{r12,r11,r10,r8}_ft_e3.pt`.

## Checks (flight settings: mask + EMA 0.7; net = same-way − wrong-way turns)
On trial_72's own frames (`bench_trial72`; a held-out test for the old models, seen for the new):

| model | old | new |
|---|---|---|
| r12 | 82.8 | 82.8 |
| r11 | 77.0 | 81.6 |
| r10 | 73.6 | 82.8 |
| r8 | 77.0 | 81.6 |

None steers the wrong way on it, before or after. On the expert's own path the old models already turned correctly
most of the time, so the layout-7 pole hits likely come from positions the demo never visits (drift next to a pole).
One demo cannot cover those: more layout-7 demos, including recoveries from too close / too far sideways, are the fix.

No regression elsewhere (`bench`, clean / dark / hue; `python ai_outputs/r12_table.py training_results/l7/bench`, all7
columns are nan because only 3 conditions ran). The other team's demos are the only set no model trained on:
clean net r12 64.8 -> 65.8, r11 60.8 -> 61.4, r10 58.6 -> 61.5, r8 61.5 -> 63.4. r8's run is also held-out on own / third /
expert: 58.8 -> 57.1, 62.4 -> 61.9, 45.9 -> 46.3 (within seed noise).

## Fly
Same command as before (`--smooth 0.7 --land-distance 3.15 --max-time 50 --stall-land 2.8 --hysteresis 0.1`), A/B on
layout 7 against the originals: `l7__r12_ft_e3` vs r12 first (r12 = the team's pick), then `l7__r11_ft_e3` (r11 was the
only one through layout 7 on the first try).
