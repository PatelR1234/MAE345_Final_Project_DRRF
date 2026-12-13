#!/bin/bash
# r6 batch 3: the 15-epoch r3 recipe on every own demo (comb_1_all = + the 4 held-out own demos) for flying,
# then a 20-epoch run to see if the out-of-team gain keeps growing. The other team's set stays unseen.
until grep -q "batch2 finished" training_results/r6/batch2.out; do sleep 20; done
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
COMMON="--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --init models/mnv3_all.pt --lr 1e-4 --aug robust --label-smoothing 0.2"
OC() { $PY -W ignore ai_outputs/overfit_check.py "$@" --csv training_results/r6/overfit.csv 2>&1 | grep -v "^  \|Loaded"; }
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $COMMON --name r6__$name "$@" > training_results/r6/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
C=checkpoints/r6__
run r3_e15_alldata_s20 --data train_data/comb_1_all --epochs 15 --seed 20
OC ${C}r3_e15_alldata_s20.pt &
run r3_e15_alldata_s21 --data train_data/comb_1_all --epochs 15 --seed 21
OC ${C}r3_e15_alldata_s21.pt &
run lc_r3_e20_s0 --data train_data/comb_1 --epochs 20 --seed 0 --save-every
OC ${C}lc_r3_e20_s0_ep{12,15,20}.pt
wait
echo "$(date +%T) batch3 finished"
