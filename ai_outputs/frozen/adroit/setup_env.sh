#!/bin/bash
# One-time setup on the Adroit LOGIN node (it has internet; compute nodes don't).
#   cd /scratch/network/rp1080/mae345-il && bash ai_outputs/frozen/adroit/setup_env.sh
set -e
BASE=/scratch/network/rp1080/mae345-il
ENV=/scratch/network/rp1080/conda-envs/mae345-il
cd $BASE
if [ -f mae345_bundle.zip ] && [ ! -d train_data/b21t3 ]; then unzip -q mae345_bundle.zip && echo "unzipped bundle"; fi
module purge
module load anaconda3/2024.6 2>/dev/null || module load anaconda3
if [ ! -d $ENV ]; then
  conda create -y --prefix $ENV python=3.11
fi
source activate $ENV 2>/dev/null || conda activate $ENV
pip install -q torch torchvision timm transformers opencv-python-headless numpy matplotlib
python -c "import torch, transformers, cv2; print('torch', torch.__version__, 'cuda build', torch.version.cuda, '| transformers', transformers.__version__)"
export TORCH_HOME=$HOME/.cache/torch HF_HOME=$HOME/.cache/huggingface
python ai_outputs/frozen/adroit/cache_weights.py
du -sh $HOME/.cache 2>/dev/null; echo "setup done"
