"""Download + cache both frozen backbones (needs internet: run on the Adroit login node or adroit-vis, not in a job).
torch.hub -> $TORCH_HOME, Hugging Face -> $HF_HOME (setup_env.sh points both at ~/.cache)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import torch
from frozen_model import FrozenBackbone
for name in ('dinov2', 'depth_anything_v2'):
    m = FrozenBackbone(name, pretrained=True)
    out = m(torch.zeros(1, 3, 144, 256))
    print(f'{name}: cached, feature map {tuple(out.shape)}')
