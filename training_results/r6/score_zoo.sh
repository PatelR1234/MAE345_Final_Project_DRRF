#!/bin/bash
# Every other r3 / r4 recipe checkpoint (none trained on other-team data) on the other team's held-out demos.
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
CK=$(ls checkpoints/r3__*.pt checkpoints/r4__*.pt | grep -v "alldata\|r3__ft_comb1_e9_rob_ls2_s\|r4__ft_comb1_e9_rob2_cons_s")
$PY -W ignore ai_outputs/overfit_check.py $CK --csv training_results/r6/zoo_other.csv --sets oth 2>&1 | grep -v "^  \|^Loaded"
echo done
