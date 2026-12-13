#!/bin/bash
# r6 batch 2: more seeds of the r3 recipe trained 15 epochs (lc_r3_e15_s0 reached other-team pole agreement
# 68.8-69.3 from epoch 9 on, vs 66.0 +- 0.7 for the 15 r3 9-epoch seeds), every epoch saved for SWA.
until grep -q "batch1 finished" training_results/r6/batch1.out; do sleep 20; done
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
BASE="--data train_data/comb_1 --arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --init models/mnv3_all.pt --lr 1e-4"
R3="--aug robust --label-smoothing 0.2"
OC() { $PY -W ignore ai_outputs/overfit_check.py "$@" --csv training_results/r6/overfit.csv 2>&1 | grep -v "^  \|Loaded"; }
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $BASE --name r6__$name "$@" > training_results/r6/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
C=checkpoints/r6__
for s in 1 2 3; do
  run lc_r3_e15_s$s $R3 --epochs 15 --seed $s --save-every
  files=""; for k in $(seq 8 15); do files="$files ${C}lc_r3_e15_s${s}_ep$k.pt"; done
  $PY ai_outputs/soup.py --out ${C}lc_r3_e15_s${s}_swa8-15.pt $files
  OC ${C}lc_r3_e15_s${s}_ep{9,12,15}.pt ${C}lc_r3_e15_s${s}_swa8-15.pt &
done
wait
echo "$(date +%T) batch2 finished"
