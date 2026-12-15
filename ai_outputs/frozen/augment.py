"""
Demo-day robustness for the frozen-backbone policies.

Training (GPU, on an ImageNet-normalized [B, 3, H, W] batch, per-sample random parameters): `train_aug`
  geometry   small rotation / shift / zoom (camera mounting differs between sessions, as dataloader's RandomAffine)
  lighting   brightness, contrast, gamma, per-channel gain (white balance), a smooth left-right or top-bottom
             lighting gradient (a lamp on one side)
  colour     YIQ hue rotation + saturation, RGB channel permutation, grayscale (recoloured obstacles)
  analog     5.8 GHz breakup: horizontal sync tearing, interference lines, snow, interlace darkening, chroma
             loss, plus blur. Every op is left/right symmetric in expectation, so steering labels stay valid.

Evaluation (numpy, BGR uint8 saved frame, fixed seeded parameters): `PERTURB` = dark, bright, hue, chswap,
static. Written separately from the training ops (different code and parameter draws), so an evaluation
score isn't just a replay of a training transform; the static test is still close to its training op.
"""
import itertools
import math

import cv2
import numpy as np
import torch
import torchvision.transforms.v2.functional as TF

MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)
_PERMS = torch.tensor(list(itertools.permutations(range(3))))
_RGB2YIQ = torch.tensor([[0.299, 0.587, 0.114], [0.596, -0.274, -0.322], [0.211, -0.523, 0.312]])


def _u(B, lo, hi, dev, shape=(1, 1, 1)):
    return torch.empty((B,) + shape, device=dev).uniform_(lo, hi)


def _p(B, p, dev):
    return (torch.rand(B, 1, 1, 1, device=dev) < p).float()


def random_affine(x, gen=None):
    """Per-sample RandomAffine(degrees=3, translate=(0.05, 0.08), scale=(0.95, 1.08)); fill 0 = mean colour."""
    H, W = x.shape[-2:]
    out = torch.empty_like(x)
    for b in range(x.shape[0]):
        r = torch.rand(4, generator=gen).tolist()
        out[b] = TF.affine(x[b], angle=(r[0] * 2 - 1) * 3,
                           translate=[round((r[1] * 2 - 1) * 0.05 * W), round((r[2] * 2 - 1) * 0.08 * H)],
                           scale=0.95 + r[3] * 0.13, shear=[0.0, 0.0])
    return out


def analog_static(x, p=0.4):
    """x in [0, 1]. Sync tearing (row bands shifted either way), interference lines, snow, interlace, chroma loss."""
    B, C, H, W = x.shape
    dev = x.device
    on = torch.rand(B, device=dev) < p
    if not on.any():
        return x
    y = x[on].clone()
    n = y.shape[0]
    for _ in range(3):                                                     # sync tearing
        y0 = torch.randint(0, H, (n,), device=dev)
        bh = torch.randint(3, max(4, H // 8), (n,), device=dev)
        shift = torch.randint(-W // 16, W // 16 + 1, (n,), device=dev)
        rows = torch.arange(H, device=dev).view(1, H)
        band = (rows >= y0[:, None]) & (rows < (y0 + bh)[:, None])         # [n, H]
        cols = (torch.arange(W, device=dev).view(1, 1, W) - shift.view(n, 1, 1)) % W
        shifted = torch.gather(y, 3, cols.view(n, 1, 1, W).expand(n, C, H, W))
        y = torch.where(band.view(n, 1, H, 1), shifted, y)
    lines = (torch.rand(n, 1, H, 1, device=dev) < 0.04).float()           # interference lines
    level = torch.where(torch.rand(n, 1, H, 1, device=dev) < 0.5, 0.1, 0.9)
    y = y * (1 - 0.7 * lines) + 0.7 * lines * level
    y = y + torch.randn_like(y) * _u(n, 0.02, 0.08, dev)                 # snow
    il = torch.ones(1, 1, H, 1, device=dev)
    il[..., 1::2, :] = 0.85
    y = y * torch.where(torch.rand(n, 1, 1, 1, device=dev) < 0.5, il, torch.ones_like(il))   # interlace
    g = y.mean(1, keepdim=True)
    a = _u(n, 0.0, 0.5, dev)                                               # chroma loss
    y = (1 - a) * y + a * g
    out = x.clone()
    out[on] = y.clamp(0, 1)
    return out


def blur(x, p=0.2):
    on = torch.rand(x.shape[0], device=x.device) < p
    if on.any():
        x = x.clone()
        x[on] = TF.gaussian_blur(x[on], kernel_size=5, sigma=1.2)
    return x


def train_aug(x_norm, strength=1.0, gen=None):
    dev = x_norm.device
    B = x_norm.shape[0]
    mean = torch.tensor(MEAN, device=dev).view(1, 3, 1, 1)
    std = torch.tensor(STD, device=dev).view(1, 3, 1, 1)
    x = random_affine(x_norm, gen)
    x = (x * std + mean).clamp(0, 1)
    s = strength

    # colour: channel permutation (p 0.3), hue rotation + saturation (YIQ), grayscale (p 0.15)
    idx = torch.randint(0, 6, (B,), device=dev)
    idx[torch.rand(B, device=dev) >= 0.3] = 0
    x = x[torch.arange(B, device=dev)[:, None], _PERMS.to(dev)[idx]]
    M = _RGB2YIQ.to(dev)
    yiq = torch.einsum('ij,bjhw->bihw', M, x)
    th = (torch.rand(B, device=dev) * 2 - 1) * math.pi * s * (torch.rand(B, device=dev) < 0.5)
    sat = _u(B, 1 - 0.5 * s, 1 + 0.3 * s, dev, ())
    c, sn = torch.cos(th) * sat, torch.sin(th) * sat
    i2 = c.view(B, 1, 1) * yiq[:, 1] - sn.view(B, 1, 1) * yiq[:, 2]
    q2 = sn.view(B, 1, 1) * yiq[:, 1] + c.view(B, 1, 1) * yiq[:, 2]
    x = torch.einsum('ij,bjhw->bihw', torch.linalg.inv(M), torch.stack([yiq[:, 0], i2, q2], 1)).clamp(0, 1)
    gray = (0.299 * x[:, :1] + 0.587 * x[:, 1:2] + 0.114 * x[:, 2:]).expand_as(x)
    x = torch.where(_p(B, 0.15, dev) > 0, gray, x)

    # lighting: gamma, brightness, contrast, white balance, lighting gradient
    x = x.clamp(1e-4, 1) ** torch.exp(_u(B, -0.5 * s, 0.5 * s, dev))
    x = x * _u(B, 1 - 0.55 * s, 1 + 0.5 * s, dev)
    m = x.mean((1, 2, 3), keepdim=True)
    x = (x - m) * _u(B, 1 - 0.5 * s, 1 + 0.3 * s, dev) + m
    x = x * _u(B, 1 - 0.15 * s, 1 + 0.15 * s, dev, (3, 1, 1))
    H, W = x.shape[-2:]
    ramp_x = torch.linspace(-1, 1, W, device=dev).view(1, 1, 1, W)
    ramp_y = torch.linspace(-1, 1, H, device=dev).view(1, 1, H, 1)
    k = _u(B, -0.4 * s, 0.4 * s, dev) * _p(B, 0.4, dev)
    x = x * (1 + k * torch.where(_p(B, 0.5, dev) > 0, ramp_x, ramp_y))
    x = x.clamp(0, 1)

    # analog video
    x = blur(x)
    x = analog_static(x)
    return (x.clamp(0, 1) - mean) / std


# ------------------------------------------------------------- evaluation
def _hue_bgr(im, deg):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    hsv[..., 0] = ((hsv[..., 0].astype(np.int32) + int(deg / 2)) % 180).astype(np.uint8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def _static_bgr(im, seed):
    rng = np.random.default_rng(seed)
    h, w = im.shape[:2]
    x = cv2.GaussianBlur(im, (3, 3), 0).astype(np.float32)
    for _ in range(int(rng.integers(2, 5))):
        y0, bh = int(rng.integers(0, h)), int(rng.integers(4, max(5, h // 8)))
        x[y0:y0 + bh] = np.roll(x[y0:y0 + bh], int(rng.integers(-40, 41)), axis=1)
    rows = rng.random(h) < 0.05
    if rows.any():
        x[rows] = 0.3 * x[rows] + 0.7 * rng.choice([25.0, 230.0], size=(int(rows.sum()), 1, 1))
    x += rng.normal(0, 14, x.shape)
    x[1::2] *= 0.85
    x = 0.7 * x + 0.3 * x.mean(2, keepdims=True)
    return np.clip(x, 0, 255).astype(np.uint8)


PERTURB = {
    'clean':  None,
    'dark':   lambda im, s: np.clip((im / 255.0) ** 1.6 * 0.45 * 255, 0, 255).astype(np.uint8),   # low light
    'bright': lambda im, s: np.clip((im / 255.0) ** 0.7 * 1.35 * 255, 0, 255).astype(np.uint8),  # over-exposed
    'hue':    lambda im, s: _hue_bgr(im, 120),                                                    # recoloured scene
    'chswap': lambda im, s: np.ascontiguousarray(im[:, :, ::-1]),                                # red <-> blue
    'static': _static_bgr,                                                                         # analog breakup
}
