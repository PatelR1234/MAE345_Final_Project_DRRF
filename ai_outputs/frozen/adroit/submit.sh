#!/bin/bash
# Submit training (2 backbones in parallel) + the benchmark after both finish.
#   cd /scratch/network/rp1080/mae345-il && bash ai_outputs/frozen/adroit/submit.sh
cd /scratch/network/rp1080/mae345-il && mkdir -p logs results checkpoints
T=$(sbatch --parsable ai_outputs/frozen/adroit/train.slurm)
E=$(sbatch --parsable --dependency=afterok:$T ai_outputs/frozen/adroit/eval.slurm)
echo "train array $T, eval $E (starts when both training tasks succeed)"
squeue -u $USER
