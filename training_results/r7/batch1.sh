#!/bin/bash
# r7 batch 1 (Dec 13): the r3 recipe (fine-tune mnv3_all, --aug robust, label smoothing 0.2; NO robust2 / consistency,
# which r6 found hurt out of team) on staff + own + the other team's 52 training trials.
#   oth1    = train_data/oth_1     staff + own x1 + other x1
#   othown2 = train_data/oth_own2  staff + own x2 + other x1 (keeps our course weighted)
#   e15     = r6's finding: 15 epochs beat 9 out of team
# Held-out runs (own 8 19 30 41 and other 5 15 24 40 50 57 left out), 2 seeds each. Waits for r6 batch 5 (GPU).
PY=C:/Users/patel/miniconda3/envs/mae345/python.exe
until grep -q "batch5 finished" training_results/r6/batch5.out 2>/dev/null; do sleep 30; done
FT="--arch mobilenet_v3_small --mode classify --train-all --device cuda --num-workers 12 --init models/mnv3_all.pt --lr 1e-4 --aug robust --label-smoothing 0.2"
run() { name=$1; shift; echo "$(date +%T) start $name"; $PY -u ai_outputs/train.py $FT --name r7__$name "$@" > training_results/r7/logs/$name.log 2>&1; echo "$(date +%T) done $name ($?)"; }
for s in 0 1; do
  run ft_oth1_e9_rob_ls2_s$s     --data train_data/oth_1    --epochs 9  --seed $s
  run ft_othown2_e9_rob_ls2_s$s  --data train_data/oth_own2 --epochs 9  --seed $s
  run ft_oth1_e15_rob_ls2_s$s    --data train_data/oth_1    --epochs 15 --seed $s
done
echo "$(date +%T) training finished; benchmarking"
$PY -W ignore ai_outputs/evaluate_policies.py checkpoints/r7__*.pt \
  models/r3__ft_comb1_e9_rob_ls2_s0.pt models/r3__ft_comb1_e9_rob_ls2_s2.pt \
  models/r6__ft_comb1_e15_rob_ls2_s0.pt models/r6__ft_comb1_e15_rob_ls2_s1.pt \
  models/r5__ft_oth1own2_e9_r2c_s1.pt models/r5__ft_oth1own2_e9_r2c_s14.pt \
  models/r3__ft_comb1_e9_rob_ls2_alldata_s21.pt \
  --out training_results/r7/benchmark > training_results/r7/benchmark.log 2>&1
echo "$(date +%T) r7 batch1 finished"
