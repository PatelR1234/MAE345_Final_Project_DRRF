"""Compact table from n15_eval.sh outputs (flight_bench results.csv): one row per model and side-to-diag setting.

  python ai_outputs/n15_table.py training_results/n15/wise training_results/n15/ho ... [--s2d 0.45]
Columns (means over conditions): X/wall/recovery held-out net, wrong, blind sideways, slide; other team net;
layout 7 net; artificial 13-set mean net and the worst set (hard stripes); logged flights toward-box net and % sideways.
"""
import argparse
from pathlib import Path

import pandas as pd


def main():
    p = argparse.ArgumentParser()
    p.add_argument('dirs', nargs='+')
    p.add_argument('--s2d', type=float, nargs='+', default=[0.0, 0.45])
    p.add_argument('--out', default=None)
    a = p.parse_args()
    d = pd.concat([pd.read_csv(f) for x in a.dirs for f in Path(x).glob('*/results.csv')]).drop_duplicates(
        ['ckpt', 'set', 'condition', 's2d', 'hyst'])
    d = d[d.s2d.isin(a.s2d)]
    rows = []
    for (ck, s2d), g in d.groupby(['ckpt', 's2d']):
        m = lambda s, k='net': g[g.set == s][k].mean()
        art = g[g.set.str.startswith('heldout_') & (g.condition == 'clean') &
                ~g.set.isin(['heldout_xw', 'heldout_other', 'heldout_l7'])]
        rows.append(dict(model=ck, s2d=s2d, xw_net=m('heldout_xw'), xw_wrong=m('heldout_xw', 'wrong'),
                         xw_blind=m('heldout_xw', 'blind'), xw_slide=m('heldout_xw', 'slide'),
                         other_net=m('heldout_other'), l7_net=m('heldout_l7'), art_mean=art.net.mean(),
                         stripes=m('heldout_u_stripes'), flights_box=m('flights'), flights_side=m('flights', 'side')))
    t = pd.DataFrame(rows).round(1).sort_values(['s2d', 'model'])
    txt = '\n'.join(['| ' + ' | '.join(t.columns) + ' |', '|' + '---|' * len(t.columns)] +
                    ['| ' + ' | '.join(str(v) for v in r) + ' |' for r in t.itertuples(index=False)])
    print(txt)
    if a.out:
        Path(a.out).write_text(txt + '\n')


if __name__ == '__main__':
    main()
