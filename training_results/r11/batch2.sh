#!/bin/bash
# r11 all-data finals (seeds 20, 21) of the two closest recipes (none passed every gate; see SUMMARY.md):
#   ftr8_exp2thr_both_e4 (plan's main bet) and ftall_exp2thr_both_e12.
# exp2_thr_all = train_data/exp2_all (nothing held out) + all 17 third-room trials (thr_17), like r8's comb1_thr_all.
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
FT="--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --label-smoothing 0.2 --no-hover-weight --data train_data/exp2_thr_all --aug both"
R8=models/r8__ft_comb1thr_e9_rob_ls2_s1.pt
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $FT --name r11__$name "$@" > training_results/r11/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
for s in 20 21; do
  run ftr8_exp2thr_both_e4_alldata_s$s   --init $R8 --lr 5e-5 --epochs 4 --seed $s
  run ftall_exp2thr_both_e12_alldata_s$s --init models/mnv3_all.pt --lr 1e-4 --epochs 12 --seed $s
done
$PY -W ignore ai_outputs/evaluate_policies.py checkpoints/r11__*alldata*.pt $R8 models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt models/r10__ftr3_exp2_e4_alldata_s21.pt \
  --sets train_data/heldout train_data/heldout_other train_data/heldout_third train_data/heldout_expert \
  --out training_results/r11/benchmark_alldata > training_results/r11/benchmark_alldata.log 2>&1
echo "$(date +%T) r11 batch2 finished"
