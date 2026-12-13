#!/bin/bash
# Seed variance (Codevilla et al. 2019) on the other team's held-out demos: all r3 and r4 recipe seeds.
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
CK=$(ls checkpoints/r3__ft_comb1_e9_rob_ls2_s*.pt checkpoints/r4__ft_comb1_e9_rob2_cons_s*.pt)
$PY -W ignore ai_outputs/overfit_check.py $CK --csv training_results/r6/seeds_other.csv --sets oth 2>&1 | grep -v "^  \|^Loaded"
echo done
