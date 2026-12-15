#!/bin/bash
#SBATCH --job-name=frozen-eval
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:20:00
#SBATCH --output=logs/eval_%j.out
cd /scratch/network/rp1080/mae345-il
module purge; module load anaconda3/2024.6 2>/dev/null || module load anaconda3
source activate /scratch/network/rp1080/conda-envs/mae345-il 2>/dev/null || conda activate /scratch/network/rp1080/conda-envs/mae345-il
export TORCH_HOME=$HOME/.cache/torch HF_HOME=$HOME/.cache/huggingface HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
python -u ai_outputs/frozen/evaluate_policies.py checkpoints/frozen__*_b21t3_s*.pt models/r12__scr_b21t3_e12_s3.pt \
    --num-workers 4 --out results/bench
cat results/bench/report.md
