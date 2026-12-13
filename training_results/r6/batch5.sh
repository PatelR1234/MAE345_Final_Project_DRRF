#!/bin/bash
# r6 batch 5: all-data (comb_1_all: staff + every own demo, held-out ones included) version of the batch-4 recipe
# (15 epochs, --aug-strength 0.6), seeds 20 and 21 like the other all-data finals. Only the other team's held-out
# trials are a fair test for these (they saw train_data/heldout).
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
BASE="--data train_data/comb_1_all --arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --init models/mnv3_all.pt --lr 1e-4 --aug robust --label-smoothing 0.2"
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $BASE --name r6__$name "$@" > training_results/r6/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
for s in 20 21; do
  run r3_e15_rob06_alldata_s$s --aug-strength 0.6 --epochs 15 --seed $s
  $PY -W ignore ai_outputs/overfit_check.py checkpoints/r6__r3_e15_rob06_alldata_s$s.pt --csv training_results/r6/style.csv --sets oth 2>&1 | grep -v "^  \|Loaded" &
done
wait
echo "$(date +%T) batch5 finished"
