#!/bin/bash
# Scores batch-1 runs as they finish: learning-curve epochs (own + other team) and SWA (Izmailov et al. 2018) =
# the average of the last epochs' weights (soup.py), against the same run's final epoch.
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
C=checkpoints/r6__
OC() { $PY -W ignore ai_outputs/overfit_check.py "$@" --csv training_results/r6/overfit.csv 2>&1 | grep -v "^  \|Loaded"; }
wait_for() { until grep -q "done $1" training_results/r6/batch1.out; do sleep 30; done; }
swa() { run=$1; from=$2; to=$3; files=""; for k in $(seq $from $to); do files="$files ${C}${run}_ep$k.pt"; done
        $PY ai_outputs/soup.py --out ${C}${run}_swa${from}-${to}.pt $files; }
wait_for lc_r3_e15_s0
swa lc_r3_e15_s0 8 15; swa lc_r3_e15_s0 5 9
OC ${C}lc_r3_e15_s0_ep{1,3,5,7,9,12,15}.pt ${C}lc_r3_e15_s0_swa8-15.pt ${C}lc_r3_e15_s0_swa5-9.pt
for run in lc_r3_e9_s1 lc_r4_e9_s0 r3_wd05_e9_s0 lc_r3_e9_s2; do
  wait_for $run
  swa $run 5 9
  OC ${C}${run}_ep{3,6,9}.pt ${C}${run}_swa5-9.pt
done
echo "$(date +%T) scoring finished"
