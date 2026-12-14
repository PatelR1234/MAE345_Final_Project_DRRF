"""
Policy network + the helpers that training, evaluation and flight all share.

Everything that decides "what the network sees" or "what an output means" lives
here, so train.py, evaluate.py and fly_policy.py can't drift apart:
  * build_model(config)       the same architecture from the saved config
  * select_state(state, cfg)  which state entries (if any) the model takes
  * nearest_action_class / denormalize_actions
                              network output -> [vx, vy, vz, yaw_rate] command
"""

import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent  # repo root: dataloader.py, il_dataset/, checkpoints/
sys.path.insert(0, str(ROOT))

import torch
import torch.nn as nn
import torchvision

from dataloader import STATE_KEYS

# Typical size of each action dimension, so "nearest action" isn't dominated by
# yaw_rate (45 deg/s) next to velocities (0.2 m/s).
ACTION_SCALE = torch.tensor([0.2, 0.2, 0.2, 45.0])


# --------------------------------------------------------------------- model
def _backbone(arch: str, pretrained: bool):
    """Image encoder -> (module producing a [B, C, h, w] feature MAP, C).
    The usual global average pool is left off on purpose: it would throw away
    WHERE things are in the image, and left vs right is the whole decision."""
    if arch == 'resnet18':
        w = torchvision.models.ResNet18_Weights.DEFAULT if pretrained else None
        net = torchvision.models.resnet18(weights=w)
        return nn.Sequential(*list(net.children())[:-2]), 512          # drop avgpool + fc
    if arch == 'mobilenet_v3_small':
        w = torchvision.models.MobileNet_V3_Small_Weights.DEFAULT if pretrained else None
        return torchvision.models.mobilenet_v3_small(weights=w).features, 576
    if arch == 'mobilenet_v3_large':   # r13 (Dec 14): ~4x the compute of small, same 5x8 feature map at 144x256
        w = torchvision.models.MobileNet_V3_Large_Weights.DEFAULT if pretrained else None
        return torchvision.models.mobilenet_v3_large(weights=w).features, 960
    if arch == 'small_cnn':  # from scratch; fast, but needs more data / epochs
        def block(i, o):
            return nn.Sequential(nn.Conv2d(i, o, 3, stride=2, padding=1), nn.BatchNorm2d(o), nn.ReLU(inplace=True))
        return nn.Sequential(block(3, 32), block(32, 64), block(64, 128), block(128, 128), block(128, 256)), 256
    raise ValueError(f"unknown arch {arch!r} (resnet18, mobilenet_v3_small, mobilenet_v3_large, small_cnn)")


class GridAvgPool(nn.Module):
    """Same bins and output as nn.AdaptiveAvgPool2d(grid), written out with slices because
    MPS (Apple GPU) refuses adaptive pooling when the input size isn't divisible by the grid
    (mobilenet at 144x256 gives 5x8 -> 3x4). No parameters, so old checkpoints load unchanged."""

    def __init__(self, grid=(3, 4)):
        super().__init__()
        self.grid = grid

    def forward(self, x):
        H, W = x.shape[-2:]
        oh, ow = self.grid
        rows = []
        for i in range(oh):
            r0, r1 = (i * H) // oh, -((-(i + 1) * H) // oh)
            rows.append(torch.stack([x[..., r0:r1, (j * W) // ow:-((-(j + 1) * W) // ow)].mean(dim=(-2, -1))
                                     for j in range(ow)], dim=-1))
        return torch.stack(rows, dim=-2)


class SpatialPool(nn.Module):
    """Feature map -> flat vector that keeps a coarse layout: 1x1 conv down to
    `ch` channels, then average into a `grid` (rows x cols) of cells."""

    def __init__(self, in_ch, ch=64, grid=(3, 4)):
        super().__init__()
        self.net = nn.Sequential(nn.Conv2d(in_ch, ch, 1), nn.BatchNorm2d(ch), nn.ReLU(inplace=True),
                                 GridAvgPool(grid), nn.Flatten())
        self.out_dim = ch * grid[0] * grid[1]

    def forward(self, x):
        return self.net(x)


class Policy(nn.Module):
    """Image (+ optional state) -> logits over the action set, or a 4-d action."""

    def __init__(self, arch='resnet18', n_out=10, state_dim=0, pretrained=True, dropout=0.3):
        super().__init__()
        self.backbone, ch = _backbone(arch, pretrained)
        self.pool = SpatialPool(ch)
        feat_dim = self.pool.out_dim
        self.state_net = None
        if state_dim > 0:
            self.state_net = nn.Sequential(nn.Linear(state_dim, 64), nn.ReLU(inplace=True))
            feat_dim += 64
        self.head = nn.Sequential(
            nn.Dropout(dropout), nn.Linear(feat_dim, 256), nn.ReLU(inplace=True),
            nn.Dropout(dropout), nn.Linear(256, n_out))

    def forward(self, image, state=None):
        f = self.pool(self.backbone(image))
        if self.state_net is not None:
            f = torch.cat([f, self.state_net(state)], dim=1)
        return self.head(f)


def build_model(config: dict, pretrained: bool = False) -> Policy:
    """Same network as in training. pretrained=False at load time: the saved
    weights replace the ImageNet ones anyway, and it avoids a download."""
    return Policy(arch=config['arch'], n_out=config['n_out'], state_dim=len(config['state_keys']),
                  pretrained=pretrained, dropout=config.get('dropout', 0.3))


# -------------------------------------------------------------------- inputs
def state_indices(config: dict):
    return [STATE_KEYS.index(k) for k in config['state_keys']]


def select_state(state_normalized: torch.Tensor, config: dict):
    """Pick the configured entries from a normalized [B, 9] state (None if image-only)."""
    if not config['state_keys']:
        return None
    return state_normalized[:, state_indices(config)]


# ------------------------------------------------------------------- outputs
def nearest_action_class(actions: torch.Tensor, action_set: torch.Tensor) -> torch.Tensor:
    """Index of the closest action-set entry for each [B, 4] action (raw units)."""
    d = ((actions[:, None, :] - action_set[None]) / ACTION_SCALE).pow(2).sum(-1)
    return d.argmin(1)


def denormalize_actions(out: torch.Tensor, stats: dict, config: dict) -> torch.Tensor:
    if config.get('normalize_actions'):
        return out * stats['action_stats']['std'] + stats['action_stats']['mean']
    return out
