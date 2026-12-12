"""Corruptions that NO training augmentation produces: a fair test of robustness.

robust_aug.PERTURBATIONS are drawn from the same family as `train.py --aug robust`, so a model trained with it
is partly tested on its own training distribution. These six are made differently (OpenCV on the raw frame)
and none of them is in robust_aug's transform:

    jpeg       heavy JPEG compression (quality 8): 8x8 block artefacts, colour bleeding
    pixelate   6x nearest-neighbour downsampling (blocky, unlike a bilinear resolution drop)
    flare      lens flare / glare: bright bloom in the upper centre + a milky veil over the whole frame
    stripes    hard-edged window shadows: dark vertical bars (period ~1/5 of the width), symmetric about the centre
    tint       magenta camera tint with washed-out colours (a bad analog white balance)
    fog        haze: frame blended towards light grey, slightly soft

Every one is left/right symmetric, so it can't help or hurt one steering side. Rendered once into
train_data/heldout_u_<name>/ by make_synthetic.py --unseen, scored by score_robust.py (column `unseen`).
"""
import cv2
import numpy as np


def jpeg(img):
    ok, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 8])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


def pixelate(img, f=6):
    h, w = img.shape[:2]
    small = cv2.resize(img, (w // f, h // f), interpolation=cv2.INTER_AREA)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)


def flare(img):
    h, w = img.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    d2 = ((xs - w / 2) / w) ** 2 + ((ys - 0.15 * h) / h) ** 2
    bloom = 0.85 * np.exp(-d2 / 0.03) + 0.18
    x = img.astype(np.float32) / 255
    x = 1 - (1 - x) * (1 - bloom[..., None])          # screen blend: brightens, never darkens
    return (x.clip(0, 1) * 255 + 0.5).astype(np.uint8)


def stripes(img):
    h, w = img.shape[:2]
    period = w / 5
    xs = np.abs(np.arange(w) - w / 2)                  # symmetric about the centre
    dark = ((xs / period) % 1.0) > 0.6
    m = np.where(dark, 0.45, 1.0).astype(np.float32)
    return (img.astype(np.float32) * m[None, :, None]).clip(0, 255).astype(np.uint8)


def tint(img):
    x = img.astype(np.float32)
    gray = x.mean(2, keepdims=True)
    x = gray + 0.5 * (x - gray)                        # washed-out colours
    x = x * np.array([1.18, 0.78, 1.18], np.float32)   # BGR: magenta
    return x.clip(0, 255).astype(np.uint8)


def fog(img):
    x = cv2.GaussianBlur(img, (0, 0), 1.5).astype(np.float32)
    x = 0.55 * x + 0.45 * 205
    return x.clip(0, 255).astype(np.uint8)


UNSEEN = {'jpeg': jpeg, 'pixelate': pixelate, 'flare': flare, 'stripes': stripes, 'tint': tint, 'fog': fog}


if __name__ == '__main__':
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    img = cv2.imread(str(root / 'imitation_data' / 'trial_05' / 'images' / 'frame_000100.jpg'))
    if img is None:
        img = (np.random.rand(370, 640, 3) * 255).astype(np.uint8)
    out = [img] + [f(img) for f in UNSEEN.values()]
    for name, f in UNSEEN.items():                     # symmetry check: corrupt(mirror) == mirror(corrupt)
        a, b = f(img[:, ::-1].copy()), f(img)[:, ::-1]
        print(f'{name:9s} mirror diff {np.abs(a.astype(int) - b.astype(int)).mean():.2f}')
    small = [cv2.resize(o, (320, 185)) for o in out]
    small.append(np.zeros_like(small[0]))
    sheet = np.vstack([np.hstack(small[i:i + 4]) for i in range(0, 8, 4)])
    dst = root / 'eval_videos' / 'unseen_examples.jpg'
    dst.parent.mkdir(exist_ok=True)
    cv2.imwrite(str(dst), sheet)
    print('wrote', dst, '(original, ' + ', '.join(UNSEEN) + ')')
