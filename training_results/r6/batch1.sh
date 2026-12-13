#!/bin/bash
# r6 batch 1: learning curves (every epoch saved) and regularisation, staff + own x1 only, so
# train_data/heldout_other (another team's demos) is a true out-of-team test for every run.
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
BASE="--data train_data/comb_1 --arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --init models/mnv3_all.pt --lr 1e-4"
R3="--aug robust --label-smoothing 0.2"
R4="--aug robust2 --label-smoothing 0.2 --consistency 1"
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $BASE --name r6__$name "$@" > training_results/r6/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
run lc_r3_e15_s0 $R3 --epochs 15 --seed 0 --save-every
run lc_r3_e9_s1 $R3 --epochs 9 --seed 1 --save-every
run lc_r4_e9_s0 $R4 --epochs 9 --seed 0 --save-every
run r3_wd05_e9_s0 $R3 --weight-decay 0.05 --epochs 9 --seed 0 --save-every
run lc_r3_e9_s2 $R3 --epochs 9 --seed 2 --save-every
echo "$(date +%T) batch1 finished"
