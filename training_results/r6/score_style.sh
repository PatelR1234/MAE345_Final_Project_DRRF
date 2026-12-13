#!/bin/bash
# Style-independent metrics (steer_rate, opp, steer_poles) on both held-out sets for representative models.
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
C=checkpoints
CK="models/mnv3_all.pt $C/r3__ft_comb1_e9_rob_ls2_s{0,1,2,10,11,13}.pt $C/r4__ft_comb1_e9_rob2_cons_s{0,1,10,11,13,14}.pt $C/r6__lc_r3_e15_s{0,1,2}.pt"
$PY -W ignore ai_outputs/overfit_check.py $(eval echo $CK) --csv training_results/r6/style.csv 2>&1 | grep -v "^  \|^Loaded"
echo done
