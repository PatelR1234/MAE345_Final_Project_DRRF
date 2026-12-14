#!/bin/bash
# r10 (Dec 13 evening): ai_outputs/TRAINING_PLAN_asuszenbook.md "Round r10", as written there.
# Expert demos 44-71 (MAE345_expert_demos_2026-12-13.zip, SHA-256 checked), 56 excluded, 52 + 65 held out
# (train_data/heldout_expert). Folders: train_data/exp2, train_data/exp3 (merge_demos.py, plan commands).
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
FT="--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --aug robust --label-smoothing 0.2 --no-hover-weight"
R3=models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $FT --name r10__$name "$@" > training_results/r10/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
for s in 0 1 2 3; do
  run ftr3_exp2_e4_s$s  --init $R3 --lr 5e-5 --epochs 4 --data train_data/exp2 --seed $s
  run ftr3_exp3_e4_s$s  --init $R3 --lr 5e-5 --epochs 4 --data train_data/exp3 --seed $s
  run ftall_exp2_e9_s$s --init models/mnv3_all.pt --lr 1e-4 --epochs 9 --data train_data/exp2 --seed $s
done
echo "$(date +%T) training finished; benchmarking"
$PY -W ignore ai_outputs/evaluate_policies.py checkpoints/r10__*.pt $R3 \
  models/r3__ft_comb1_e9_rob_ls2_s0.pt models/r3__ft_comb1_e9_rob_ls2_s2.pt \
  --sets train_data/heldout train_data/heldout_other train_data/heldout_expert \
  --out training_results/r10/benchmark > training_results/r10/benchmark.log 2>&1
echo "$(date +%T) r10 batch1 finished"
