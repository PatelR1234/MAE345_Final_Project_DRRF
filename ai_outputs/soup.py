"""Model soup: average the weights of several fine-tunes that started from the same checkpoint.

    python ai_outputs/soup.py --out checkpoints/r3__soup_e9_rob.pt checkpoints/r3__ft_comb1_e9_rob_s*.pt

All robust-round fine-tunes start from models/mnv3_all.pt, so their weights stay in one basin and a plain
average is usually at least as good as the members, often more robust (Wortsman et al. 2022, "Model soups").
The result is an ordinary checkpoint (same arch, stats, config as the first member): fly / score it as is.
BatchNorm running statistics are averaged too. Refuses members with a different config, action set or crop.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

import argparse
import torch


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('ckpts', nargs='+')
    p.add_argument('--out', required=True)
    p.add_argument('--weights', type=float, nargs='+', default=None,
                   help='one weight per checkpoint (normalized), e.g. 0.5 0.5 = WiSE-FT style interpolation')
    a = p.parse_args()
    cks = [torch.load(c, map_location='cpu', weights_only=False) for c in a.ckpts]
    first = cks[0]
    for c, path in zip(cks[1:], a.ckpts[1:]):
        for k in ('arch', 'mode', 'n_out'):
            if c['config'][k] != first['config'][k]:
                sys.exit(f"{path}: config {k} differs")
        if c['stats']['action_set'] != first['stats']['action_set'] or c['stats']['crop_top'] != first['stats']['crop_top']:
            sys.exit(f"{path}: action set / crop differs")
    w = a.weights or [1.0] * len(cks)
    if len(w) != len(cks):
        sys.exit('--weights needs one value per checkpoint')
    w = [x / sum(w) for x in w]
    sd = {}
    for k, v in first['model'].items():
        if v.is_floating_point():
            sd[k] = sum(wi * c['model'][k].float() for wi, c in zip(w, cks))
        else:                                   # e.g. BatchNorm num_batches_tracked
            sd[k] = v
    out = dict(first, model=sd, epoch=None, val=None,
               args=dict(soup_of=[str(Path(c).name) for c in a.ckpts], weights=w))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    torch.save(out, a.out)
    print(f"soup of {len(cks)} -> {a.out}")


if __name__ == '__main__':
    main()
