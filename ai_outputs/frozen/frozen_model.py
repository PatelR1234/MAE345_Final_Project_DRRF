"""
Frozen-backbone policy shared by ai_outputs/frozen/{train_policy, evaluate_policies, hil_dry_run, fly_policy}.py.

    backbone (frozen, never trained)          -> [B, C, h, w] patch-feature map (position kept)
      dinov2             DINOv2 ViT-S/14 (torch.hub)            C = 384, 11x19 tokens at 144x256
      depth_anything_v2  Depth-Anything-V2-Small-hf (transformers): its DINOv2 encoder's last-layer patch tokens
                         + its predicted relative depth, averaged onto the same token grid  C = 384 + 1
    PooledProjection: average into a 3x4 grid of cells -> 1x1 conv (C -> 64) + BN + ReLU -> flatten (768)
    head: dropout -> 256 -> ReLU -> dropout -> n_classes      (only PooledProjection.proj + head train)

The 144x256 network input (dataloader.preprocess_frame / CrazyflieILDataset, ImageNet-normalized, the same
normalization both backbones were trained with) is zero-padded by 5 px per side to 154x266 = 11x19 patches
of 14 px. Zero after normalization = the ImageNet mean colour.

No global pooling anywhere (CLAUDE.md: it discards where the poles are; left vs right is the decision).
The 3x4 cell features of a frozen backbone never change, so train_policy.py computes them once per image and
view (cache) and trains the head on those; Policy.forward_cells(cells) is that path.
"""
import torch
import torch.nn as nn
import torch.nn.functional as F

# Last DINOv2 commit whose hub code still runs on python 3.9 (the Mac's mae345 env); newer code uses
# `float | None` (3.10+). skip_validation: torch.hub otherwise only accepts branch tips / tags.
DINOV2_REPO = 'facebookresearch/dinov2:4d83ffd4f4b39df112cef7ed7833de7ebf3a202e'
DEPTH_ANYTHING = 'depth-anything/Depth-Anything-V2-Small-hf'
BACKBONES = ('dinov2', 'depth_anything_v2')
PATCH = 14


def pad14(x):
    H, W = x.shape[-2:]
    ph, pw = (-H) % PATCH, (-W) % PATCH
    return F.pad(x, (pw // 2, pw - pw // 2, ph // 2, ph - ph // 2))


class FrozenBackbone(nn.Module):
    def __init__(self, name, pretrained=True):
        super().__init__()
        self.name = name
        if name == 'dinov2':
            self.net = torch.hub.load(DINOV2_REPO, 'dinov2_vits14', pretrained=pretrained, trust_repo=True,
                                      skip_validation=True, verbose=False)
            self.out_ch = 384
        elif name == 'depth_anything_v2':
            from transformers import AutoConfig, AutoModelForDepthEstimation
            if pretrained:
                self.net = AutoModelForDepthEstimation.from_pretrained(DEPTH_ANYTHING)
            else:   # architecture only; the checkpoint's state dict supplies the weights
                self.net = AutoModelForDepthEstimation.from_config(AutoConfig.from_pretrained(DEPTH_ANYTHING))
            self.out_ch = 384 + 1
        else:
            raise ValueError(f'unknown backbone {name!r} ({", ".join(BACKBONES)})')
        for q in self.net.parameters():
            q.requires_grad_(False)

    def train(self, mode=True):           # always eval: frozen, and no dropout / drop-path at any time
        return super().train(False)

    def forward(self, x):
        x = pad14(x)
        h, w = x.shape[-2] // PATCH, x.shape[-1] // PATCH
        if self.name == 'dinov2':
            t = self.net.forward_features(x)['x_norm_patchtokens']                # [B, h*w, 384]
            return t.transpose(1, 2).reshape(x.shape[0], -1, h, w)
        out = self.net(pixel_values=x, output_hidden_states=True)
        t = out.hidden_states[-1][:, 1:]                                          # drop CLS -> [B, h*w, 384]
        t = t.transpose(1, 2).reshape(x.shape[0], -1, h, w)
        d = out.predicted_depth.unsqueeze(1).float()                              # relative inverse depth
        d = d / d.flatten(1).mean(1).clamp_min(1e-6).view(-1, 1, 1, 1)            # scale-free per frame
        d = F.adaptive_avg_pool2d(d, (h, w))
        return torch.cat([t.float(), d], 1)


class GridAvgPool(nn.Module):
    """nn.AdaptiveAvgPool2d(grid) written with slices (MPS refuses non-divisible adaptive pooling, e.g. 11x19 -> 3x4)."""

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


class PooledProjection(nn.Module):
    """Grid average first, then 1x1 conv + BN + ReLU per cell (conv and BN are linear per location, so before
    the ReLU this equals conv-then-pool) -> the cell features can be cached."""

    def __init__(self, in_ch, ch=64, grid=(3, 4)):
        super().__init__()
        self.grid = GridAvgPool(grid)
        self.proj = nn.Sequential(nn.Conv2d(in_ch, ch, 1), nn.BatchNorm2d(ch), nn.ReLU(inplace=True), nn.Flatten())
        self.out_dim = ch * grid[0] * grid[1]

    def forward(self, x):
        return self.proj(self.grid(x))


class FrozenPolicy(nn.Module):
    def __init__(self, backbone, n_out, dropout=0.3, pretrained=True):
        super().__init__()
        self.backbone = FrozenBackbone(backbone, pretrained)
        self.pool = PooledProjection(self.backbone.out_ch)
        self.head = nn.Sequential(nn.Dropout(dropout), nn.Linear(self.pool.out_dim, 256), nn.ReLU(inplace=True),
                                  nn.Dropout(dropout), nn.Linear(256, n_out))

    def cells(self, image):
        """[B, C, 3, 4] frozen cell features (what train_policy.py caches)."""
        return self.pool.grid(self.backbone(image).float())

    def forward_cells(self, cells):
        return self.head(self.pool.proj(cells))

    def forward(self, image, state=None):
        return self.forward_cells(self.cells(image))


def build_policy(config, pretrained=False):
    """pretrained=False at load time: the checkpoint's state dict holds every weight (backbone included).
    DINOv2 then needs only its hub code (cached after the first load); Depth Anything only its config."""
    return FrozenPolicy(config['backbone'], config['n_out'], config.get('dropout', 0.3), pretrained)


def load_checkpoint(path, device='cpu'):
    ck = torch.load(path, map_location='cpu', weights_only=False)
    model = build_policy(ck['config'])
    model.load_state_dict(ck['model'])
    return model.to(device).eval(), ck


def pick_device(name='auto'):
    if name != 'auto':
        return torch.device(name)
    if torch.cuda.is_available():
        return torch.device('cuda')
    if getattr(torch.backends, 'mps', None) is not None and torch.backends.mps.is_available():
        return torch.device('mps')
    return torch.device('cpu')


def is_hover(a):
    return not any(abs(float(v)) > 1e-9 for v in a)


def flight_mask(action_set):
    """Classes fly_policy may pick: forward, sideways and the forward diagonals (no back / up / down / yaw / hover)."""
    return torch.tensor([float(a[0]) >= 0 and float(a[2]) == 0 and float(a[3]) == 0 and not is_hover(a)
                         for a in action_set])


def action_name(a):
    vx, vy, vz, yaw = (float(v) for v in a)
    parts = []
    if vx: parts.append('fwd' if vx > 0 else 'back')
    if vy: parts.append('left' if vy > 0 else 'right')
    if vz: parts.append('up' if vz > 0 else 'down')
    if yaw: parts.append('yawL' if yaw > 0 else 'yawR')
    return '-'.join(parts) or 'hover'
