"""
Load a trained classifier for flight: raw BGR 640x480 camera frame -> command.

    from predict import load_policy
    policy = load_policy('runs/resnet18_weighted_aug/best.pt')
    vx, vy, vz, yaw_rate, probs = policy(frame)     # frame straight from cv2.VideoCapture.read()

The frame goes through dataloader.preprocess_frame with the crop and image size
saved in the checkpoint, the same path the training images took.

Self-test (no camera, no drone):
    python ai_outputs/classifier/predict.py --ckpt runs/<run>/best.pt
rebuilds raw camera frames from validation demo images and checks that
preprocess_frame gives the same tensors as the dataloader, and that the policy's
probabilities equal the model's output on the dataloader's tensor.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # repo root: dataloader.py, il_dataset/, runs/
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import argparse

import cv2
import numpy as np
import torch
import torch.nn.functional as F

from dataloader import CrazyflieILDataset, preprocess_frame
from models import build_model, pick_device


class Policy:
    """Callable: raw BGR frame [480, 640, 3] uint8 -> (vx, vy, vz, yaw_rate, probs)."""

    def __init__(self, ckpt, device):
        self.ckpt = ckpt
        self.stats = ckpt['stats']
        self.crop_top = int(self.stats['crop_top'])
        self.image_size = tuple(self.stats['image_size'])
        self.action_set = [tuple(float(v) for v in a) for a in self.stats['action_set']]
        self.action_names = ckpt['action_names']
        self.device = device
        self.model = build_model(ckpt['arch'], ckpt['num_classes'], pretrained=False)
        self.model.load_state_dict(ckpt['model'])
        self.model.to(device).eval()

    def preprocess(self, frame_bgr):
        return preprocess_frame(frame_bgr, self.crop_top, self.image_size)

    @torch.no_grad()
    def probs_from_tensor(self, x):
        return F.softmax(self.model(x.to(self.device)), 1)[0].cpu().numpy()

    def __call__(self, frame_bgr):
        probs = self.probs_from_tensor(self.preprocess(frame_bgr))
        vx, vy, vz, yaw_rate = self.action_set[int(np.argmax(probs))]
        return vx, vy, vz, yaw_rate, probs


def load_policy(ckpt_path, device='auto') -> Policy:
    ckpt = torch.load(ckpt_path, map_location='cpu', weights_only=True)
    return Policy(ckpt, pick_device(device))


# ------------------------------------------------------------ self-test
def raw_camera_frame(ds, k):
    """The 640x480 frame the receiver would have delivered for sample k: the saved
    (already cropped) image with the recorded crop's rows put back on top. Those
    rows are black here, but preprocess_frame cuts them off again."""
    t, i = ds.samples[k]
    trial = ds.trials[t]
    saved = cv2.imread(str(trial['trial_dir'] / trial['data_log'][i]['image_path']))
    raw = np.vstack([np.zeros((trial['metadata']['crop_top'], saved.shape[1], 3), np.uint8), saved])
    assert raw.shape == (480, 640, 3), raw.shape
    return raw


def self_test(ckpt_path, data_dir, n_frames=8, device='auto', tol=1e-5):
    policy = load_policy(ckpt_path, device)
    ck = policy.ckpt
    print(f"Loaded {ckpt_path}: {ck['arch']}, {ck['num_classes']} classes, epoch {ck['epoch']}, "
          f"val acc {ck['val_acc']:.3f}, device {policy.device}, crop {policy.crop_top}, size {policy.image_size}")
    ds = CrazyflieILDataset(data_dir, trial_numbers=ck['val_trials'], stats=policy.stats, verbose=False)
    picks = np.linspace(0, len(ds) - 1, n_frames).astype(int)
    worst_x = worst_p = 0.0
    for k in picks:
        raw = raw_camera_frame(ds, k)
        sample = ds[int(k)]
        x_live = policy.preprocess(raw)[0]
        dx = float((x_live - sample['observation']).abs().max())
        vx, vy, vz, yaw, probs = policy(raw)
        p_ds = policy.probs_from_tensor(sample['observation'].unsqueeze(0))
        dp = float(np.abs(probs - p_ds).max())
        worst_x, worst_p = max(worst_x, dx), max(worst_p, dp)
        assert (vx, vy, vz, yaw) in policy.action_set
        true = policy.action_names[int(sample['action_class'])]
        pred = policy.action_names[int(np.argmax(probs))]
        t, i = ds.samples[k]
        print(f"  trial {ds.trials[t]['trial_number']:2d} frame {i:4d}: |dx| {dx:.1e}  |dp| {dp:.1e}  "
              f"pilot {true:<10} policy {pred:<10} ({probs.max():.0%}) -> "
              f"[{vx:+.2f}, {vy:+.2f}, {vz:+.2f}, {yaw:+.0f}]")
    ok = worst_x <= tol and worst_p <= 1e-4
    print(f"{'PASS' if ok else 'FAIL'}: max input difference {worst_x:.1e} (tol {tol}), "
          f"max probability difference {worst_p:.1e} (tol 1e-4)")
    if not ok:
        raise SystemExit(1)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--ckpt', required=True)
    p.add_argument('--data', default=str(ROOT / 'il_dataset'))
    p.add_argument('--frames', type=int, default=8)
    p.add_argument('--device', default='auto')
    a = p.parse_args()
    self_test(a.ckpt, a.data, a.frames, a.device)
