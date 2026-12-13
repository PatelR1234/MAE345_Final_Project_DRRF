#!/bin/bash
# r6 batch 4: 15-epoch r3 recipe with weaker augmentation (aug strength 0.6 had the best out-of-team pole
# agreement of the 6-epoch aug-strength runs: 67.1 vs 65.7 at 1.0 and 62.9 at 1.5).
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
BASE="--data train_data/comb_1 --arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --init models/mnv3_all.pt --lr 1e-4 --aug robust --label-smoothing 0.2"
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $BASE --name r6__$name "$@" > training_results/r6/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
for s in 0 1 2; do
  run r3_e15_rob06_s$s --aug-strength 0.6 --epochs 15 --seed $s
  $PY -W ignore ai_outputs/overfit_check.py checkpoints/r6__r3_e15_rob06_s$s.pt --csv training_results/r6/style.csv 2>&1 | grep -v "^  \|Loaded" &
done
wait
echo "$(date +%T) batch4 finished"
