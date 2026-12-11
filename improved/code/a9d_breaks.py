"""Diagnostic (d): Table S5 break dates. Per exposure quintile of the 22 major groups (tier 1 exposure, pandas qcut on
the rank), the monthly series of the average over the quintile's groups of log10 of the group's average risk across
states (zero cells left out), January 2015 to October 2025. ruptures Dynp, L2 cost, minimum regime 12 months, jump 1;
k = 0 to 10 breaks; k chosen by BIC = n ln(SSR / n) + p ln(n) with p = (k + 1) means + k break dates.
Run with the interpreter of the virtual environment in IMP/venv (ruptures). Appends to out/diagnostics.csv."""
import os, sys
import numpy as np, pandas as pd, ruptures as rpt
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
r = pd.read_csv(os.path.join(IMP, 'out/risk_monthly.csv'))
r = r[(r.year * 100 + r.month >= 201501) & (r.year * 100 + r.month <= 202510) & r.risk_A.notna() & (r.claims > 0)]
ex = pd.read_csv(os.path.join(IMP, 'inputs/exposure_tier1.csv'))[['soc2', 'llm']]
ex['quintile'] = pd.qcut(ex.llm.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
g = r.groupby(['soc2', 'year', 'month']).risk_A.mean().reset_index().merge(ex, on='soc2')
g['l'] = np.log10(g.risk_A)
s = g.groupby(['quintile', 'year', 'month']).l.mean().reset_index()
paper = {1: '2017-05, 2020-04, 2021-04, 2022-04', 2: '2016-04, 2017-09, 2020-04, 2021-04, 2022-04', 3: '2017-09, 2020-04, 2021-04, 2022-04, 2023-06',
         4: '2018-03, 2020-04, 2021-04, 2022-04, 2023-04', 5: '2018-04, 2020-04, 2021-04, 2022-04, 2023-04'}
rows = []
for qn in range(1, 6):
    x = s[s.quintile == qn].sort_values(['year', 'month'])
    y = x.l.values; n = len(y); dates = (x.year.astype(str) + '-' + x.month.astype(str).str.zfill(2)).values
    algo = rpt.Dynp(model='l2', min_size=12, jump=1).fit(y.reshape(-1, 1))
    best = None
    for k in range(0, 11):
        try:
            bk = [n] if k == 0 else algo.predict(n_bkps=k)
        except rpt.exceptions.BadSegmentationParameters:
            continue  # 130 months with regimes of at least 12 allow at most 9 breaks
        ssr = sum(((y[a:b] - y[a:b].mean()) ** 2).sum() for a, b in zip([0] + bk[:-1], bk))
        bic = n * np.log(ssr / n) + (2 * k + 1) * np.log(n)
        if best is None or bic < best[0]: best = (bic, k, bk)
    ours = ', '.join(dates[b] for b in best[2][:-1])
    rows.append(dict(diagnostic=f'd_breaks_quintile_{qn}', cells=n, misses=f'groups {sorted(ex[ex.quintile == qn].soc2)}; ours k={best[1]}: {ours} (BIC {best[0]:.2f}); paper: {paper[qn]}'))
    print(rows[-1]['misses'])
d = pd.read_csv(os.path.join(IMP, 'out/diagnostics.csv'))
d = pd.concat([d[~d.diagnostic.str.startswith('d_')], pd.DataFrame(rows)]); d.to_csv(os.path.join(IMP, 'out/diagnostics.csv'), index=False)
