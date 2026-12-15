#!/bin/sh
# Score n15 candidates with the flight decision rule: held-out X / wall / recovery, other team, layout 7 (clean, dark, hue),
# then the 13 artificial sets (clean) + logged flights.   sh ai_outputs/n15_eval.sh OUTNAME CKPT ...
PY=/c/Users/patel/miniconda3/envs/mae345/python.exe
name=$1; shift
$PY -W ignore ai_outputs/flight_bench.py "$@" --sets train_data/heldout_xw train_data/heldout_other train_data/heldout_l7 \
  --conditions clean dark hue --settings 0:0.1 0.45:0.1 --out training_results/n15/$name/real > /dev/null
$PY -W ignore ai_outputs/flight_bench.py "$@" --flights --sets train_data/heldout_u_flare train_data/heldout_u_fog \
  train_data/heldout_u_jpeg train_data/heldout_u_pixelate train_data/heldout_u_stripes train_data/heldout_u_tint \
  train_data/heldout_dark train_data/heldout_bright train_data/heldout_recolor train_data/heldout_blur_static \
  train_data/heldout_distort train_data/heldout_lowcontrast train_data/heldout_warm_shadow \
  --conditions clean --settings 0:0.1 0.45:0.1 --out training_results/n15/$name/art > /dev/null
echo "done $name"
