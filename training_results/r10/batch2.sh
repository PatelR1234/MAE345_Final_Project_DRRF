#!/bin/bash
# r10 all-data finals of the winning recipe (ftr3_exp2_e4): staff + own x1 + expert x2, nothing held out
# (train_data/exp2_all, merge_demos.py --expert-from 44 --expert-repeat 2 --exclude 56 --holdout --expert-holdout).
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
FT="--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --aug robust --label-smoothing 0.2 --no-hover-weight"
R3=models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $FT --name r10__$name "$@" > training_results/r10/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
for s in 20 21; do
  run ftr3_exp2_e4_alldata_s$s --init $R3 --lr 5e-5 --epochs 4 --data train_data/exp2_all --seed $s
done
$PY -W ignore ai_outputs/evaluate_policies.py checkpoints/r10__ftr3_exp2_e4_alldata_s*.pt checkpoints/r10__ftr3_exp2_e4_s2.pt $R3 --sets train_data/heldout train_data/heldout_other train_data/heldout_expert --out training_results/r10/benchmark_alldata > training_results/r10/benchmark_alldata.log 2>&1
echo "$(date +%T) r10 batch2 finished"
