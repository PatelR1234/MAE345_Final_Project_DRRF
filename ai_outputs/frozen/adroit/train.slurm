#!/bin/bash
#SBATCH --job-name=frozen-il
#SBATCH --array=0-1                 # 0 = dinov2, 1 = depth_anything_v2 (run in parallel)
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:20:00
#SBATCH --output=logs/train_%A_%a.out
BACKBONES=(dinov2 depth_anything_v2)
B=${BACKBONES[$SLURM_ARRAY_TASK_ID]}
cd /scratch/network/rp1080/mae345-il
module purge; module load anaconda3/2024.6 2>/dev/null || module load anaconda3
source activate /scratch/network/rp1080/conda-envs/mae345-il 2>/dev/null || conda activate /scratch/network/rp1080/conda-envs/mae345-il
export TORCH_HOME=$HOME/.cache/torch HF_HOME=$HOME/.cache/huggingface HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
echo "$(date) $B on $(hostname): $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader)"
python -u ai_outputs/frozen/train_policy.py --backbone $B --data train_data/b21t3 --seeds 0 1 2 3 \
    --num-workers 4 --cache checkpoints/frozen_cache --out checkpoints
echo "$(date) done"
