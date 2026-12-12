"""Lighting / colour / lens-distortion transforms: one implementation, three uses.

  * training:   `robust_gpu_aug(batch)` on the normalized [B,3,H,W] GPU batch (train.py --aug robust).
                Fresh random parameters per sample, every step.
  * synthetic:  `make_synthetic.py` renders extra copies of the demos, each under ONE fixed "scene"
                (`sample_scene`) for the whole flight: another room light, recoloured obstacles, another
                lens. Saved as ordinary demo folders, so the dataloader reads them like real demos.
  * evaluation: `score_heldout.py --perturb` scores a policy on held-out demos under the fixed
                corruptions in PERTURBATIONS (`corrupt_bgr`).

Everything works on float images in [0, 1], shape [B,3,H,W] (RGB), with per-sample parameters, so the
same code runs on a 144x256 GPU batch and on a 370x640 frame. The flight-time preprocessing
(dataloader.preprocess_frame) is NOT touched: these are training / test transforms only.

Left/right: every random parameter is drawn from a distribution symmetric in left/right (rotation,
keystone, gradient direction, shadow position), so the augmentation doesn't teach a steering bias.
The labels never change here (the dataloader's mirroring already handles flips).
"""
import math

import numpy as np
import torch
import torch.nn.functional as F

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)

# Parameter names and their "do nothing" values
NEUTRAL = dict(barrel=0.0, rot=0.0, ty=0.0, keystone=0.0,
               gain=1.0, contrast=1.0, gamma=1.0, sat=1.0, hue=0.0, gray=0.0,
               light_type=0.0, light_ang=0.0, light_amt=0.0, light_pos=0.0, light_width=0.3,
               blur=0.0, noise=0.0, static=0.0)
# per-channel white balance gain is separate (shape [B,3]): 'wb'


def _full(B, dev, **over):
    P = {k: torch.full((B,), float(over.get(k, v)), device=dev) for k, v in NEUTRAL.items()}
    wb = over.get('wb', (1.0, 1.0, 1.0))
    P['wb'] = torch.tensor(wb, dtype=torch.float32, device=dev).expand(B, 3).clone()
    return P


def _u(B, dev, lo, hi):
    return torch.empty(B, device=dev).uniform_(lo, hi)


def _on(B, dev, p):
    return (torch.rand(B, device=dev) < p).float()


def sample_params(B, dev, strength=1.0):
    """Random parameters for B samples. strength scales every range (0 = off, 1 = default)."""
    s = strength
    P = _full(B, dev)
    geo = _on(B, dev, 0.5)
    P['barrel'] = geo * _u(B, dev, -0.12, 0.12) * s
    P['rot'] = geo * _u(B, dev, -4.0, 4.0) * s                 # degrees (camera roll)
    P['ty'] = geo * _u(B, dev, -0.06, 0.06) * s                # camera pitch: vertical shift (fraction of H)
    P['keystone'] = geo * _u(B, dev, -0.06, 0.06) * s          # perspective: top vs bottom width
    P['gain'] = torch.exp(_u(B, dev, -0.6, 0.45) * s)          # ~0.55 .. 1.57
    P['contrast'] = torch.exp(_u(B, dev, -0.6, 0.4) * s)       # ~0.55 .. 1.5
    P['gamma'] = torch.exp(_u(B, dev, -0.45, 0.45) * s)
    P['wb'] = torch.exp(torch.empty(B, 3, device=dev).uniform_(-0.18, 0.18) * s)
    P['sat'] = torch.exp(_u(B, dev, -0.9, 0.4) * s)
    P['hue'] = _on(B, dev, 0.35) * _u(B, dev, -math.pi, math.pi) * min(s, 1.0)   # recoloured obstacles
    P['gray'] = _on(B, dev, 0.1 * min(s, 1.0))
    lt = torch.randint(0, 4, (B,), device=dev).float()          # 0 none, 1 gradient, 2 spot/vignette, 3 shadow band
    P['light_type'] = lt * _on(B, dev, 0.6)
    P['light_ang'] = _u(B, dev, -math.pi, math.pi)
    P['light_amt'] = _u(B, dev, 0.2, 0.6) * s
    P['light_pos'] = _u(B, dev, -0.8, 0.8)
    P['light_width'] = _u(B, dev, 0.1, 0.4)
    P['blur'] = _on(B, dev, 0.25) * _u(B, dev, 0.0, 1.0) * s
    P['noise'] = _on(B, dev, 0.4) * _u(B, dev, 0.0, 0.05) * s
    P['static'] = _on(B, dev, 0.15) * _u(B, dev, 0.0, 1.0) * s
    return P


# ---------------------------------------------------------------- the transform
def _geometry(x, P):
    B, _, H, W = x.shape
    dev = x.device
    if not (P['barrel'].abs().sum() + P['rot'].abs().sum() + P['ty'].abs().sum() + P['keystone'].abs().sum()):
        return x
    ys, xs = torch.meshgrid(torch.linspace(-1, 1, H, device=dev), torch.linspace(-1, 1, W, device=dev),
                            indexing='ij')
    u = xs.expand(B, H, W)
    v = ys.expand(B, H, W)
    a = (P['rot'] * math.pi / 180).view(B, 1, 1)
    asp = W / H                                    # rotate in square pixels
    u, v = (u * asp * torch.cos(a) - v * torch.sin(a)) / asp, u * asp * torch.sin(a) + v * torch.cos(a)
    r2 = u ** 2 + v ** 2
    k = P['barrel'].view(B, 1, 1)
    u, v = u * (1 + k * r2), v * (1 + k * r2)
    u = u * (1 + P['keystone'].view(B, 1, 1) * v)
    v = v + 2 * P['ty'].view(B, 1, 1)
    grid = torch.stack([u, v], dim=-1)
    return F.grid_sample(x, grid, mode='bilinear', padding_mode='reflection', align_corners=True)


def _blur(x):
    k = torch.tensor([1., 4., 6., 4., 1.], device=x.device)
    k = (k / k.sum())
    C = x.shape[1]
    x = F.conv2d(F.pad(x, (2, 2, 0, 0), mode='replicate'), k.view(1, 1, 1, 5).expand(C, 1, 1, 5), groups=C)
    return F.conv2d(F.pad(x, (0, 0, 2, 2), mode='replicate'), k.view(1, 1, 5, 1).expand(C, 1, 5, 1), groups=C)


def apply(x, P, gen=None):
    """x: [B,3,H,W] RGB in [0,1]. P: dict of per-sample parameters (see NEUTRAL). Returns [0,1]."""
    B, _, H, W = x.shape
    dev = x.device
    view = lambda t: t.view(B, 1, 1, 1)
    x = _geometry(x, P)

    # colour: hue rotation in YIQ, saturation, grayscale
    yiq = torch.tensor([[0.299, 0.587, 0.114], [0.596, -0.274, -0.322], [0.211, -0.523, 0.312]], device=dev)
    rgb = torch.linalg.inv(yiq)
    q = torch.einsum('ij,bjhw->bihw', yiq, x)
    c, s = torch.cos(P['hue']), torch.sin(P['hue'])
    i2 = c.view(B, 1, 1) * q[:, 1] - s.view(B, 1, 1) * q[:, 2]
    q2 = s.view(B, 1, 1) * q[:, 1] + c.view(B, 1, 1) * q[:, 2]
    sat = (P['sat'] * (1 - P['gray'])).view(B, 1, 1)
    q = torch.stack([q[:, 0], i2 * sat, q2 * sat], 1)
    x = torch.einsum('ij,bjhw->bihw', rgb, q).clamp(0, 1)

    # global lighting: contrast around the image mean, gamma, gain, white balance
    m = x.mean(dim=(1, 2, 3), keepdim=True)
    x = ((x - m) * view(P['contrast']) + m).clamp(1e-4, 1)
    x = x ** view(P['gamma'])
    x = x * view(P['gain']) * P['wb'].view(B, 3, 1, 1)

    # local lighting
    lt = P['light_type']
    if (lt > 0).any():
        ys, xs = torch.meshgrid(torch.linspace(-1, 1, H, device=dev), torch.linspace(-1, 1, W, device=dev),
                                indexing='ij')
        ang = P['light_ang'].view(B, 1, 1)
        proj = xs * torch.cos(ang) + ys * torch.sin(ang)              # [-1.4, 1.4] along a direction
        amt = P['light_amt'].view(B, 1, 1)
        grad = 1 + amt * proj / 1.4                                    # 1: brighter on one side
        cx, cy = P['light_pos'].view(B, 1, 1), (P['light_pos'] * 0.5).view(B, 1, 1) * torch.sin(ang)
        d2 = (xs - cx) ** 2 + (ys - cy) ** 2
        spot = 1 - amt + amt * 2 * torch.exp(-d2 / 0.6)                # 2: spotlight with dark vignette
        band = 1 - amt * torch.exp(-((proj - P['light_pos'].view(B, 1, 1)) / P['light_width'].view(B, 1, 1)) ** 2)  # 3
        ltv = lt.view(B, 1, 1)
        mult = torch.where(ltv == 1, grad, torch.where(ltv == 2, spot, torch.where(ltv == 3, band, torch.ones_like(grad))))
        x = x * mult.unsqueeze(1)

    # blur (blend towards a fixed blurred copy), noise, analog-video static lines
    if (P['blur'] > 0).any():
        x = x + view(P['blur']) * (_blur(_blur(x)) - x)
    if (P['noise'] > 0).any():
        x = x + view(P['noise']) * torch.randn(x.shape, device=dev, generator=gen)
    if (P['static'] > 0).any():
        rows = (torch.rand(B, 1, H, 1, device=dev, generator=gen) < 0.08 * view(P['static']))
        off = (torch.rand(B, 1, H, 1, device=dev, generator=gen) - 0.5) * 0.8
        x = x + rows * (off + 0.15 * torch.randn(B, 1, H, W, device=dev, generator=gen))
    return x.clamp(0, 1)


# ------------------------------------------------------------------- training
def v2_extra(x, strength=1.0):
    """Round E (`--aug robust2`) additions, on [0,1] RGB [B,3,H,W], each on a random part of the batch:
    directional motion blur, hard-edged cast shadows (1-2 sharp bars or a half-plane), a bilinear resolution
    drop, and a random 3x3 colour-mixing matrix. All left/right symmetric in distribution. None of them is
    one of unseen_corrupt.UNSEEN (JPEG blocks, nearest pixelation, flare, periodic stripes, magenta tint, fog)."""
    B, C, H, W = x.shape
    dev = x.device
    s = strength
    view = lambda t: t.view(B, 1, 1, 1)
    # motion blur: average of 7 shifted copies along a random direction, length up to ~6 px
    on = _on(B, dev, 0.25)
    if on.any():
        ang = _u(B, dev, -math.pi, math.pi)
        L = _u(B, dev, 1.0, 6.0) * s * on
        ys, xs = torch.meshgrid(torch.linspace(-1, 1, H, device=dev), torch.linspace(-1, 1, W, device=dev), indexing='ij')
        acc = torch.zeros_like(x)
        for k in torch.linspace(-0.5, 0.5, 7):
            dx = (k * L * torch.cos(ang) * 2 / W).view(B, 1, 1)
            dy = (k * L * torch.sin(ang) * 2 / H).view(B, 1, 1)
            grid = torch.stack([xs + dx, ys + dy], -1)
            acc = acc + F.grid_sample(x, grid, mode='bilinear', padding_mode='border', align_corners=True)
        x = acc / 7
    # hard shadows: sharp-edged darkening along a random direction (bars or a half-plane)
    on = _on(B, dev, 0.3)
    if on.any():
        ys, xs = torch.meshgrid(torch.linspace(-1, 1, H, device=dev), torch.linspace(-1, 1, W, device=dev), indexing='ij')
        ang = _u(B, dev, -math.pi, math.pi).view(B, 1, 1)
        proj = xs * torch.cos(ang) + ys * torch.sin(ang)
        c, w = _u(B, dev, -0.9, 0.9).view(B, 1, 1), _u(B, dev, 0.08, 0.5).view(B, 1, 1)
        half = _on(B, dev, 0.3).view(B, 1, 1)
        m = torch.where(half > 0, (proj > c).float(), ((proj - c).abs() < w).float())
        c2 = _u(B, dev, -0.9, 0.9).view(B, 1, 1)
        m = torch.maximum(m, ((proj - c2).abs() < w * 0.6).float() * _on(B, dev, 0.4).view(B, 1, 1) * (1 - half))
        amt = (_u(B, dev, 0.25, 0.6) * s).clamp(max=0.8).view(B, 1, 1) * on.view(B, 1, 1)
        x = x * (1 - amt * m).unsqueeze(1)
    # resolution drop (bilinear down 2-3x and back up): soft, unlike nearest pixelation
    on = _on(B, dev, 0.2)
    if on.any():
        f = 2 + int(torch.randint(0, 2, (1,)))
        low = F.interpolate(F.interpolate(x, size=(H // f, W // f), mode='bilinear', align_corners=False,
                                          antialias=True), size=(H, W), mode='bilinear', align_corners=False)
        x = torch.where(view(on) > 0, low, x)
    # colour mixing: I + small random matrix (channel cross-talk beyond hue / white balance)
    on = _on(B, dev, 0.3)
    if on.any():
        M = torch.eye(3, device=dev) + torch.randn(B, 3, 3, device=dev) * 0.08 * s * on.view(B, 1, 1)
        x = torch.einsum('bij,bjhw->bihw', M, x)
    return x.clamp(0, 1)


def robust_gpu_aug(x_norm, strength=1.0, v2=False):
    """Training augmentation on a normalized batch (what train.py feeds the model). v2 = + v2_extra."""
    dev = x_norm.device
    mean = torch.tensor(IMAGENET_MEAN, device=dev).view(1, 3, 1, 1)
    std = torch.tensor(IMAGENET_STD, device=dev).view(1, 3, 1, 1)
    x = (x_norm * std + mean).clamp(0, 1)
    x = apply(x, sample_params(x.shape[0], dev, strength))
    if v2:
        x = v2_extra(x, strength)
    return (x - mean) / std


# ---------------------------------------------------------- frames (numpy BGR)
def bgr_to_t(img):
    return torch.from_numpy(img[:, :, ::-1].copy()).permute(2, 0, 1).float().unsqueeze(0) / 255


def t_to_bgr(t):
    return (t[0].permute(1, 2, 0).clamp(0, 1) * 255 + 0.5).byte().numpy()[:, :, ::-1].copy()


def corrupt_bgr(img, params, seed=0):
    """Apply fixed parameters (dict, missing keys = neutral) to one uint8 BGR frame."""
    P = _full(1, 'cpu', **params)
    g = torch.Generator().manual_seed(seed)
    return t_to_bgr(apply(bgr_to_t(img), P, gen=g))


# Fixed corruptions for scoring robustness (score_heldout.py --perturb). Each is something demo day or the
# analog link can plausibly do; none flips left/right.
PERTURBATIONS = {
    'dark':        dict(gain=0.45, gamma=1.3),
    'bright':      dict(gain=1.6, gamma=0.8),
    'lowcontrast': dict(contrast=0.45),
    'recolor':     dict(hue=2.1, sat=1.2),                       # ~120 deg hue: other obstacle colours
    'warm_shadow': dict(wb=(1.25, 0.95, 0.75), light_type=1, light_ang=-1.5708, light_amt=0.5),  # warm light, darker towards the bottom
    'blur_static': dict(blur=1.0, noise=0.04, static=0.6),
    'distort':     dict(barrel=0.10, ty=0.04),
}
# wb gains are (R, G, B): frames are converted BGR -> RGB before apply()


def sample_scene(rng):
    """One fixed scene for a whole synthetic demo (numpy RandomState -> params dict)."""
    u = lambda lo, hi: float(rng.uniform(lo, hi))
    p = dict(gain=math.exp(u(-0.6, 0.45)), contrast=math.exp(u(-0.5, 0.35)), gamma=math.exp(u(-0.4, 0.4)),
             wb=tuple(math.exp(u(-0.18, 0.18)) for _ in range(3)), sat=math.exp(u(-0.7, 0.35)))
    if rng.rand() < 0.5:
        p['hue'] = u(-math.pi, math.pi)
    if rng.rand() < 0.6:
        p.update(light_type=float(rng.randint(1, 4)), light_ang=u(-math.pi, math.pi), light_amt=u(0.2, 0.5),
                 light_pos=u(-0.8, 0.8), light_width=u(0.15, 0.4))
    if rng.rand() < 0.5:
        p.update(barrel=u(-0.1, 0.1), rot=u(-3, 3), ty=u(-0.05, 0.05), keystone=u(-0.05, 0.05))
    if rng.rand() < 0.3:
        p['blur'] = u(0.2, 1.0)
    p['noise'] = u(0.0, 0.03)
    if rng.rand() < 0.2:
        p['static'] = u(0.2, 0.8)
    return p


if __name__ == '__main__':
    # Self-check: neutral params change nothing; every perturbation runs; GPU aug keeps shape / range.
    import cv2, sys, pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    img = cv2.imread(str(root / 'imitation_data' / 'trial_05' / 'images' / 'frame_000100.jpg'))
    if img is None:
        img = (np.random.rand(370, 640, 3) * 255).astype(np.uint8)
    same = corrupt_bgr(img, {})
    print('neutral max abs diff:', int(np.abs(same.astype(int) - img.astype(int)).max()))
    out = [img] + [corrupt_bgr(img, p) for p in PERTURBATIONS.values()]
    rng = np.random.RandomState(0)
    out += [corrupt_bgr(img, sample_scene(rng)) for _ in range(4)]
    x = torch.rand(8, 3, 144, 256)
    y = robust_gpu_aug((x - torch.tensor(IMAGENET_MEAN).view(1, 3, 1, 1)) / torch.tensor(IMAGENET_STD).view(1, 3, 1, 1))
    print('gpu aug shape', tuple(y.shape), 'finite', bool(torch.isfinite(y).all()))
    small = [cv2.resize(o, (320, 185)) for o in out]
    while len(small) % 4:
        small.append(np.zeros_like(small[0]))
    sheet = np.vstack([np.hstack(small[i:i + 4]) for i in range(0, len(small), 4)])
    dst = root / 'eval_videos' / 'robust_aug_examples.jpg'
    dst.parent.mkdir(exist_ok=True)
    cv2.imwrite(str(dst), sheet)
    print('wrote', dst, '(row 1: original + dark, bright, lowcontrast; then recolor, warm_shadow, blur_static,'
          ' distort; then 4 synthetic scenes)')
