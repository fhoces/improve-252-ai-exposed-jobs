"""Action 9: diagnostics, recorded, never the match. Each reruns Eq. S5 with one switch changed and is set against the
figure points with the same 4 percent rule. (a) quarterly means of the monthly cells; (b) OEWS rule B; (c) zero-claimant
pairs dropped whole; (f) the pairs Table S3 prints under DE and CA dropped whole (labels as printed; Vermont kept);
(g) the same printed columns dropped whole under the jurisdictions whose zero counts they match in our file (CA and VT);
(e) Table S6 Model 3 coefficients. (d) is in a9d_breaks.py (ruptures, in the virtual environment).
Writes out/diagnostics.csv and out/diagnostics_quarters.csv."""
import os, sys
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eq_s5 import IMP, load_risk, tier1, build, fit
from a7_a8_main import match
ROW = os.environ.get('RAW_DIR', os.path.join(IMP, 'raw'))  # folder holding materials-fetched/ (see README)
r = load_risk(); ex = tier1()
fig = pd.read_csv(os.path.join(IMP, 'inputs/fig1a_points.csv'))
s3 = pd.read_csv(os.path.join(IMP, 'inputs/table_s3.csv')); s3 = s3[s3.zero_months > 0]
pairs_f = [(st, g) for st, g in zip(s3.st_label, s3.soc2) if st in ('DE', 'CA')]
relabel = {'DE': 'CA', 'CA': 'VT'}  # printed column -> our jurisdiction with the same zero counts (out/table_s3_columns.txt)
pairs_g = [(relabel[st], g) for st, g in zip(s3.st_label, s3.soc2) if st in ('DE', 'CA')]
runs = {'main': {}, 'a_quarterly_means': dict(unit='quarterly'), 'b_oews_rule_B': dict(rule='B'), 'c_zero_pairs_whole': dict(zeros='pairs'),
        'f_table_s3_DE_CA_pairs_as_printed': dict(zeros=pairs_f), 'g_table_s3_DE_CA_pairs_as_matched_CA_VT': dict(zeros=pairs_g)}
rows, qrows = [], []
for name, kw in runs.items():
    d = build(r, ex, **kw); o, mod = fit(d); m = match(o, fig)
    lo = m.loc[m.value_pct.idxmin()]
    rows.append(dict(diagnostic=name, cells=len(d), quarters_within_4pct=int(m.match.sum()), quarters=len(m),
                     largest_gap_quarter=m.loc[m.rel_gap.abs().idxmax(), 'quarter'], largest_gap_pct=round(100 * m.rel_gap.abs().max(), 1),
                     median_gap_pct=round(100 * m.rel_gap.abs().median(), 2), lowest_quarter=lo.quarter, lowest_value=round(lo.value_pct, 2),
                     v2025Q4=round(m[m.quarter == '2025Q4'].value_pct.iloc[0], 2), misses=' '.join(m[~m.match].quarter)))
    qrows.append(m[['quarter', 'value_pct']].rename(columns={'value_pct': name}).set_index('quarter'))
q = pd.concat(qrows, axis=1).join(fig.assign(quarter=fig.year.astype(str) + 'Q' + fig.quarter.astype(str)).set_index('quarter').value_pct.rename('figure'))
q.round(3).to_csv(os.path.join(IMP, 'out/diagnostics_quarters.csv'))
# (e) Table S6 Model 3: log10 p ~ fed + llm + llm x fed + state FE + month-of-year FE, monthly cells, zero cells dropped
fed = pd.read_csv(os.path.join(ROW, 'materials-fetched/fred-2026-12-10/FEDFUNDS.csv'))
fed['year'] = fed.observation_date.str[:4].astype(int); fed['month'] = fed.observation_date.str[5:7].astype(int)
d = build(r, ex).merge(fed[['year', 'month', 'FEDFUNDS']], on=['year', 'month']).rename(columns={'FEDFUNDS': 'fed'})
d['lp'] = np.log10(d.p)
m3 = smf.ols('lp ~ fed + llm + llm:fed + C(st) + C(month)', data=d).fit()
m2 = smf.ols('lp ~ fed + C(st) + C(month)', data=d).fit()
m1 = smf.ols('lp ~ C(st) + C(month)', data=d).fit()
e = dict(diagnostic='e_table_s6_model3', cells=len(d),
         misses=f"Model 3: fed {m3.params['fed']:.3f} (paper -0.042), llm {m3.params['llm']:.3f} (paper -0.467), llm x fed {m3.params['llm:fed']:.3f} (paper 0.075), "
                f"R2 {m3.rsquared:.3f} (paper 0.379); risk lower at fed 0: {100 * (1 - 10 ** m3.params['llm']):.0f} percent (paper 66), "
                f"at fed 5: {100 * (1 - 10 ** (m3.params['llm'] + 5 * m3.params['llm:fed'])):.0f} percent (paper 19); "
                f"Model 1 R2 {m1.rsquared:.3f} (paper 0.325), Model 2 R2 {m2.rsquared:.3f} (paper 0.350), fed {m2.params['fed']:.3f} (paper -0.042)")
rows.append(e)
out = pd.DataFrame(rows); out.to_csv(os.path.join(IMP, 'out/diagnostics.csv'), index=False)
print(out.to_string(index=False))
