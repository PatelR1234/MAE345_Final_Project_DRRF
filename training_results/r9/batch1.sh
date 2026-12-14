#!/bin/bash
# r9 batch 1 (Dec 13): the hover fix. r7 found the r3 recipe predicts hover on 5% (comb_1) to 37% (oth_own2) of
# frames: sqrt class weights x label smoothing. Same recipe + train.py --no-hover-weight, on:
#   comb_1    (r3 itself: does the fix help the flight-tested recipe?)
#   oth_own2  (best r7 recipe)
#   comb1_thr (r8: + the new room's 11 trials)
# 2 seeds each, held-out runs. Waits for r8 (GPU), then benchmarks with r7 / r8 / references on all 3 held-out sets.
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
until grep -q "r8 batch1 finished" training_results/r8/batch1.out 2>/dev/null; do sleep 30; done
FT="--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --init models/mnv3_all.pt --lr 1e-4 --aug robust --label-smoothing 0.2 --no-hover-weight"
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $FT --name r9__$name "$@" > training_results/r9/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
for s in 0 1; do
  run ft_comb1_e9_rob_ls2_nh_s$s    --data train_data/comb_1    --epochs 9 --seed $s
  run ft_othown2_e9_rob_ls2_nh_s$s  --data train_data/oth_own2  --epochs 9 --seed $s
  run ft_comb1thr_e9_rob_ls2_nh_s$s --data train_data/comb1_thr --epochs 9 --seed $s
done
echo "$(date +%T) training finished; benchmarking"
$PY -W ignore ai_outputs/evaluate_policies.py checkpoints/r9__*.pt checkpoints/r8__*.pt \
  checkpoints/r7__ft_othown2_e9_rob_ls2_s0.pt checkpoints/r7__ft_othown2_e9_rob_ls2_s1.pt \
  models/r3__ft_comb1_e9_rob_ls2_s0.pt models/r3__ft_comb1_e9_rob_ls2_s2.pt \
  models/r6__ft_comb1_e15_rob_ls2_s0.pt models/r6__ft_comb1_e15_rob_ls2_s1.pt \
  models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt \
  --sets train_data/heldout train_data/heldout_other train_data/heldout_third \
  --out training_results/r9/benchmark > training_results/r9/benchmark.log 2>&1
echo "$(date +%T) r9 batch1 finished"
