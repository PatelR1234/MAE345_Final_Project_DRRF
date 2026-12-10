"""
Image-only action classifier, shared by train.py and predict.py.

    build_model(arch, num_classes, pretrained)   torchvision backbone + spatial head
    action_name(action)                          [vx, vy, vz, yaw_rate] -> "fwd-left", ...
    pick_device(name)                            'auto' -> mps if available, else cpu

The head does NOT use global average pooling: averaging the feature map over
the whole image throws away WHERE a pole is, and left vs right is the decision.
The backbone's feature map goes through a 1x1 conv and is averaged into a
3x4 grid of cells, which keeps a coarse layout, then an MLP.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # repo root: dataloader.py, il_dataset/, runs/
sys.path.insert(0, str(ROOT))

import torch
import torch.nn as nn
import torchvision

ARCHS = ('resnet18', 'mobilenet_v3_small')


def _backbone(arch: str, pretrained: bool):
    """-> (module giving a [B, C, h, w] feature map, C)."""
    if arch == 'resnet18':
        w = torchvision.models.ResNet18_Weights.DEFAULT if pretrained else None
        net = torchvision.models.resnet18(weights=w)
        return nn.Sequential(*list(net.children())[:-2]), 512          # drop avgpool + fc
    if arch == 'mobilenet_v3_small':
        w = torchvision.models.MobileNet_V3_Small_Weights.DEFAULT if pretrained else None
        return torchvision.models.mobilenet_v3_small(weights=w).features, 576
    raise ValueError(f"unknown arch {arch!r}, choose from {ARCHS}")


class GridPool(nn.Module):
    """nn.AdaptiveAvgPool2d(grid) + flatten, written out cell by cell (same bins
    as PyTorch) because MPS only supports sizes that divide evenly (5x8 -> 3x4 doesn't)."""

    def __init__(self, grid=(3, 4)):
        super().__init__()
        self.grid = tuple(grid)

    def forward(self, x):
        h, w = x.shape[-2:]
        gh, gw = self.grid
        cells = []
        for i in range(gh):
            r0, r1 = (i * h) // gh, -(-((i + 1) * h) // gh)
            for j in range(gw):
                c0, c1 = (j * w) // gw, -(-((j + 1) * w) // gw)
                cells.append(x[:, :, r0:r1, c0:c1].mean((2, 3)))
        return torch.stack(cells, -1).flatten(1)           # [B, C * gh * gw]


class ActionClassifier(nn.Module):
    def __init__(self, arch='resnet18', num_classes=5, pretrained=True,
                 pool_ch=64, grid=(3, 4), hidden=256, dropout=0.3):
        super().__init__()
        self.arch = arch
        self.backbone, c = _backbone(arch, pretrained)
        self.pool = nn.Sequential(nn.Conv2d(c, pool_ch, 1), nn.BatchNorm2d(pool_ch), nn.ReLU(inplace=True),
                                  GridPool(grid))
        self.head = nn.Sequential(nn.Dropout(dropout), nn.Linear(pool_ch * grid[0] * grid[1], hidden),
                                  nn.ReLU(inplace=True), nn.Dropout(dropout), nn.Linear(hidden, num_classes))

    def forward(self, x, return_features=False):
        f = self.backbone(x)                      # [B, C, h, w]; Grad-CAM hooks in here
        logits = self.head(self.pool(f))
        return (logits, f) if return_features else logits


def build_model(arch: str, num_classes: int, pretrained: bool = True) -> ActionClassifier:
    return ActionClassifier(arch, num_classes, pretrained)


def action_name(action) -> str:
    """Readable name of a keyboard command [vx, vy, vz, yaw_rate].
    Signs follow keyboard_control_IL.py: +vy = left ('a'), +yaw_rate = turn left ('q')."""
    vx, vy, vz, yaw = (float(a) for a in action)
    parts = []
    if vx:
        parts.append('fwd' if vx > 0 else 'back')
    if vy:
        parts.append('left' if vy > 0 else 'right')
    if vz:
        parts.append('up' if vz > 0 else 'down')
    if yaw:
        parts.append('yawL' if yaw > 0 else 'yawR')
    return '-'.join(parts) or 'hover'


def action_names(action_set):
    names = [action_name(a) for a in action_set]
    # Different magnitudes of the same directions would collide; number them
    return [n if names.count(n) == 1 else f"{n}#{i}" for i, n in enumerate(names)]


def pick_device(name: str = 'auto') -> torch.device:
    if name == 'auto':
        return torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
    return torch.device(name)
