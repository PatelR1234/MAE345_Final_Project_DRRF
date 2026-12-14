#!/bin/bash
# r11 (Dec 13 night): ai_outputs/TRAINING_PLAN_asuszenbook.md "Round r11", as written there.
# exp2_thr = train_data/exp2 (staff + own x1 + expert x2, 56 excluded, 52 65 held out) + the third room's 11 training
# trials (train_data/thr_11 -> trial_70xx). x2 kept: r10 found x3 no better.
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
FT="--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --label-smoothing 0.2 --no-hover-weight --data train_data/exp2_thr"
R3=models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt
R8=models/r8__ft_comb1thr_e9_rob_ls2_s1.pt
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $FT --name r11__$name "$@" > training_results/r11/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
for s in 0 1 2 3; do
  run ftr8_exp2thr_both_e4_s$s   --init $R8 --lr 5e-5 --epochs 4  --aug both   --seed $s
  run ftr8_exp2thr_rob_e4_s$s    --init $R8 --lr 5e-5 --epochs 4  --aug robust --seed $s
  run ftr3_exp2thr_both_e4_s$s   --init $R3 --lr 5e-5 --epochs 4  --aug both   --seed $s
  run ftall_exp2thr_both_e12_s$s --init models/mnv3_all.pt --lr 1e-4 --epochs 12 --aug both --seed $s
done
$PY -W ignore ai_outputs/evaluate_policies.py checkpoints/r11__*.pt models/r3__ft_comb1_e9_rob_ls2_s0.pt models/r3__ft_comb1_e9_rob_ls2_s2.pt \
  checkpoints/r8__ft_comb1thr_e9_rob_ls2_s0.pt $R8 checkpoints/r10__ftr3_exp2_e4_s*.pt $R3 \
  --sets train_data/heldout train_data/heldout_other train_data/heldout_third train_data/heldout_expert \
  --out training_results/r11/benchmark > training_results/r11/benchmark.log 2>&1
echo "$(date +%T) r11 batch1 finished"
