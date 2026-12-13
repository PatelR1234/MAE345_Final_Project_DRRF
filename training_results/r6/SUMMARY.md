# Round r6 (Zenbook, Dec 13 2026 10:20-12:30): overfitting checks against another team's demos

Question: are the models overfitting our own sessions, and does the held-out score we rank by predict flights?
On Dec 12 the r3 pick flew 7 goals / 8, the r4 pick 3 / 7 with 2 pole hits, although both score ~75 on our
held-out demos (r4 even a little higher under corruptions).

## Literature behind the checks

- Codevilla et al., "On Offline Evaluation of Vision-based Driving Models", ECCV 2018
  (https://arxiv.org/abs/1809.04843): offline prediction error correlates only weakly with driving success; a
  validation set from a different environment and better-designed metrics correlate much better.
- Codevilla et al., "Exploring the Limitations of Behavior Cloning for Autonomous Driving", ICCV 2019
  (https://arxiv.org/abs/1904.08980): behaviour cloning overfits low-diversity data, and generalisation varies a
  lot between seeds, so compare recipes over many seeds.
- Izmailov et al., "Averaging Weights Leads to Wider Optima and Better Generalization" (SWA), 2018
  (https://arxiv.org/abs/1803.05407) and Cha et al., SWAD, 2021 (https://arxiv.org/abs/2102.08604): averaging
  weights along the training trajectory finds flatter minima that transfer better to unseen domains.

## Method

- Out-of-team test set: `train_data/heldout_other` (6 demos of another team: same room and goal box, other pilot,
  other pole layouts / colours). No r3 / r4 / r6 model was trained on any other-team data, so for them it is a
  true out-of-distribution test (r5 models were, so they are left out here).
- `ai_outputs/overfit_check.py` scores both held-out sets through the flight path and adds style-independent
  metrics. The other team's pilot steers in 45% of pole-section frames, ours in 30%, so plain side agreement
  partly rewards steering more often. `opp` = of the pole-section frames where the pilot steered, % where the
  policy steered the OPPOSITE way (the dangerous error); `steer_poles` = % it steered the same way.
- `train.py --save-every` saves every epoch: learning curves and SWA (soup.py over the last epochs).
- Every r3 / r4 recipe checkpoint on disk (about 100) was rescored on the other team's set
  (`seeds_other.csv`, `zoo_other.csv`).

## Findings

1. **The other-team test separates r3 from r4 like the flights did; our own held-out set does not.**
   Over 15 r3 seeds vs 10 r4 seeds, other-team pole agreement is 65.95 +- 0.67 vs 63.48 +- 1.19 (~6 standard
   errors), while our held-out pole agreement is 69.2 vs 69.5. At the same steering rate (36%), r4 steers the
   wrong way 13.2 +- 1.6% of the time vs 8.7 +- 1.2% for r3 (6 seeds each); flown models: r3 alldata_s21 9.5%,
   r4 alldata_s20 13.4%. Within r4, seeds better on our held-out poles are worse on theirs (r = -0.73).
   On our own held-out demos, opposite steering is ~0% for every model, so the metric we ranked by could not see it.
2. **Stronger augmentation generalises worse out of team**: other-team pole agreement for aug strength 0.6 /
   1.0 / 1.5 is 67.1 / 65.7 / 62.9 (6 epochs); robust2 (r4's v2 aug) ~64-65; consistency loss 63.5. r4's
   robustness gains under our synthetic corruptions did not transfer.
3. **Longer training is not overfitting; it helps out of team.** r3 recipe for 15 epochs (4 seeds): other-team
   pole agreement 68.0 +- 0.9 vs 66.0 +- 0.7, wrong-way steering 7.0 +- 1.3% vs 8.7%, other-team NLL 1.32 vs 1.34,
   same clean score on our held-out demos (74.6 vs 74.9). Learning curve (seed 0): other-team pole agreement
   63.9 (epoch 1) -> 64.8 (3) -> 66.9 (5) -> 68.8 (9) -> 69.3 (12) -> 68.8 (15).
   20 epochs (1 seed) plateaus: wrong-way 5.3%, pole agreement 68.7 out of team, while our held-out pole agreement
   keeps falling (64.2), so 15 epochs is the stopping point.
   Cost: lower pole agreement under our synthetic corruptions (robust poles ~63.8 vs 65.5, unseen ~59.7 vs 62.1 for r3 s2);
   finding 1 says that metric rewarded the model that flew worse, so this is a trade to check in flight.
   15 epochs with weaker augmentation (`--aug-strength 0.6`, 3 seeds, batch 4): wrong-way out of team 4.5% (3.5 / 3.7 / 6.2) vs 7.0%, pole agreement 69.8 vs 68.0, but other-team steer_final 81.5 vs 84.8 (weaker aim at the box) and robust / unseen 73.5 / 71.3 vs 73.9 / 72.2. Promising next recipe (all-data version + more seeds); no model copied.
4. **SWA / weight averaging: no gain** beyond seed noise (swa5-9 and swa8-15 vs the last epoch, 8 runs).
   Weight decay 0.05 (1 seed): 67.1 other poles, within noise of the default.
5. Seed noise is large (other-team wrong-way 5.6-10% within one recipe): compare recipes over >= 4 seeds.

Replay of the Dec 10 misses (`replay_flights.py`, Dec 10 frames from `MAE345_flight_data_2026-12-10.zip`; `training_results/r6/replay_dec10.txt`): toward the box r3 pick 95.4%, r4 pick 95.6%, r6 alldata_s20 94.7% / s21 95.4% / s0 94.5%, r5 91.0-91.4%, never away. It can't separate r3 from r4 either (r4 flew worse), so it only rules out models that stop aiming at the box.

## Models copied to models/

| file | data | other poles | other wrong-way | other score |
|---|---|---|---|---|
| `r6__ft_comb1_e15_rob_ls2_alldata_s20.pt` | staff + all own demos, 15 epochs | 67.6 | 5.8% | 80.5 |
| `r6__ft_comb1_e15_rob_ls2_alldata_s21.pt` | same, other seed | 65.3 | 8.3% | 78.5 |
| `r6__ft_comb1_e15_rob_ls2_s0.pt` | without the 4 held-out own demos | 68.8 | 5.6% | 80.4 |
| `r6__ft_comb1_e15_rob_ls2_s1.pt` | same, other seed | 68.6 | 7.9% | 79.9 |
| (flown, for reference) `r3__ft_comb1_e9_rob_ls2_alldata_s21.pt`: 7/8 goals | | 65.6 | 9.5% | 79.75 |
| (flown, for reference) `r4__ft_comb1_e9_rob2_cons_alldata_s20.pt`: 3/7 goals | | 63.7 | 13.4% | 80.25 |

Files: `overfit.csv` (learning curves, SWA, both sets), `style.csv` (wrong-way metrics), `seeds_other.csv`,
`zoo_other.csv`, `scores.csv` (score_robust.py on the 15-epoch models), `batch*.sh` (exact commands), `logs/`.
