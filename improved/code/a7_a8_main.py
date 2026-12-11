"""Actions 7 and 8: Eq. S5 with the default switches (tier 1 exposure, OEWS rule A, monthly cells, zero cells dropped),
the plot beside the figure's points, and the match (ratio 1 + value/100 within 4 percent of the figure's).
Usage: a7_a8_main.py [tier1|tier2]. Writes out/fig1a_ours[_tier2].csv, .png and out/match[_tier2].txt."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eq_s5 import IMP, load_risk, tier1, build, fit
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

def match(ours, fig, tol=0.04):
    m = ours.merge(fig[['year', 'quarter', 'value_pct', 'ratio']].rename(columns={'quarter': 'q', 'value_pct': 'fig_pct', 'ratio': 'fig_ratio'}), on=['year', 'q'])
    m['our_ratio'] = 1 + m.value_pct / 100
    m['rel_gap'] = m.our_ratio / m.fig_ratio - 1
    m['match'] = m.rel_gap.abs() <= tol
    return m

if __name__ == '__main__':
    tier = sys.argv[1] if len(sys.argv) > 1 else 'tier1'
    suf = '' if tier == 'tier1' else '_tier2'
    ex = tier1() if tier == 'tier1' else pd.read_csv(os.path.join(IMP, 'inputs/exposure_tier2.csv'))[['soc2', 'llm']]
    d = build(load_risk(), ex)
    ours, mod = fit(d)
    fig = pd.read_csv(os.path.join(IMP, 'inputs/fig1a_points.csv'))
    m = match(ours, fig)
    m.to_csv(os.path.join(IMP, f'out/fig1a_ours{suf}.csv'), index=False)
    lo_o = m.loc[m.value_pct.idxmin()]; lo_f = m.loc[m.fig_pct.idxmin()]
    worst = m.loc[m.rel_gap.abs().idxmax()]
    lines = [f'Eq. S5, {tier}: cells {len(d)}, quarters {len(m)}, R2 {mod.rsquared:.4f}',
             f'MATCH (ratio within 4 percent): {int(m.match.sum())} of {len(m)} quarters',
             f'largest gap: {worst.quarter} ours {worst.value_pct:.2f} figure {worst.fig_pct:.2f} (ratio gap {100 * worst.rel_gap:+.1f} percent)',
             f'median absolute ratio gap {100 * m.rel_gap.abs().median():.1f} percent; mean difference in percent points (ours - figure) {np.mean(m.value_pct - m.fig_pct):+.2f}',
             f'lowest quarter: ours {lo_o.quarter} ({lo_o.value_pct:.2f}); figure {lo_f.quarter} ({lo_f.fig_pct:.2f})',
             f'correlation of the 44 values, ours vs figure: {np.corrcoef(m.value_pct, m.fig_pct)[0, 1]:.3f}',
             'quarter, ours, figure, ratio gap percent, match:']
    lines += [f'  {r.quarter} {r.value_pct:8.2f} {r.fig_pct:8.2f} {100 * r.rel_gap:+7.1f} {"yes" if r.match else "no"}' for r in m.itertuples()]
    open(os.path.join(IMP, f'out/match{suf}.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    t = m.year + (m.q - 1) / 4
    plt.figure(figsize=(7, 4))
    plt.plot(t, m.fig_pct, 'o-', color='#3f4fa4', alpha=.7, label='Fig. 1A, points read from the PDF')
    plt.plot(t, m.value_pct, 's--', color='#d26b1f', label=f'ours ({tier}, public data)')
    plt.axhline(0, color='grey', lw=1); plt.ylabel('UI risk change (%), fully vs not exposed'); plt.xlabel('quarter')
    plt.legend(); plt.tight_layout(); plt.savefig(os.path.join(IMP, f'out/fig1a_ours{suf}.png'), dpi=150)
