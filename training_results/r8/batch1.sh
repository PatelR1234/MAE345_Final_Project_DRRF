#!/bin/bash
# r8 batch 1 (Dec 13): r3 recipe + a third group's demos recorded in ANOTHER ROOM (raw_drone_recordings_trials_69-91.zip
# -> third_team_data/; trials 69-85 usable, 86-91 excluded: yaw keys, heading swings up to 60 deg; 11 train
# (train_data/thr_11), 6 held out (train_data/heldout_third: 70 73 76 79 82 85)).
#   comb1_thr = staff + own + new room (other team's held-out trials stay out-of-team for it)
#   oth1_thr  = staff + own + other team + new room
# Waits for r7 (GPU). Then benchmarks r7 + r8 + references on own / other / third held-out sets.
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
until grep -q "r7 batch1 finished" training_results/r7/batch1.out 2>/dev/null; do sleep 30; done
FT="--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --init models/mnv3_all.pt --lr 1e-4 --aug robust --label-smoothing 0.2"
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $FT --name r8__$name "$@" > training_results/r8/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
for s in 0 1; do
  run ft_comb1thr_e9_rob_ls2_s$s --data train_data/comb1_thr --epochs 9 --seed $s
  run ft_oth1thr_e9_rob_ls2_s$s  --data train_data/oth1_thr  --epochs 9 --seed $s
done
echo "$(date +%T) training finished; benchmarking"
$PY -W ignore ai_outputs/evaluate_policies.py checkpoints/r8__*.pt checkpoints/r7__*.pt \
  models/r3__ft_comb1_e9_rob_ls2_s0.pt models/r3__ft_comb1_e9_rob_ls2_s2.pt \
  models/r6__ft_comb1_e15_rob_ls2_s0.pt models/r6__ft_comb1_e15_rob_ls2_s1.pt \
  models/r4__ft_comb1_e9_rob2_cons_s10.pt models/r4__ft_comb1_e9_rob2_cons_s13.pt \
  models/r5__ft_oth1own2_e9_r2c_s1.pt models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt \
  --sets train_data/heldout train_data/heldout_other train_data/heldout_third \
  --out training_results/r8/benchmark > training_results/r8/benchmark.log 2>&1
echo "$(date +%T) r8 batch1 finished"
