"""Eq. S5 (PDF page 56): OLS of ln p(unemp | soc, s, t) on quarter indicators and quarter indicators times the group's
LLM exposure, no constant, no weights. Returns beta_t and 100 (exp(beta_t) - 1) by quarter.
Options (each a switch recorded in out/choices.tsv):
  rule: 'A' (May y serves every month of y, default) or 'B' (May y serves June y to May y+1)
  unit: 'monthly' (state x group x month cells, default) or 'quarterly' (mean of the monthly p over the quarter's months)
  zeros: 'cells' (cells with zero claimants dropped, default), 'pairs' (a state-group pair with any zero month in the
         window dropped whole), or a list of (st, soc2) pairs to drop whole on top of 'cells'
  exposure: DataFrame with soc2 and llm
"""
import os
import numpy as np, pandas as pd
import statsmodels.api as sm
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_risk():
    r = pd.read_csv(os.path.join(IMP, 'out/risk_monthly.csv'))
    r = r[(r.year * 100 + r.month >= 201501) & (r.year * 100 + r.month <= 202510) & (r.soc2 != 55)]
    r['q'] = (r.month - 1) // 3 + 1
    return r

def tier1():
    e = pd.read_csv(os.path.join(IMP, 'inputs/exposure_tier1.csv'))
    return e[['soc2', 'llm']]

def build(r, exposure, rule='A', unit='monthly', zeros='cells'):
    d = r.copy()
    d['p'] = d[f'risk_{rule}']
    d = d[d.p.notna()]
    if isinstance(zeros, str) and zeros == 'pairs':
        bad = d.groupby(['st', 'soc2']).claims.min().reset_index(); bad = bad[bad.claims == 0][['st', 'soc2']]
        d = d.merge(bad.assign(_bad=1), how='left', on=['st', 'soc2']); d = d[d._bad.isna()].drop(columns='_bad')
    elif not isinstance(zeros, str):
        bad = pd.DataFrame(list(zeros), columns=['st', 'soc2']).assign(_bad=1)
        d = d.merge(bad, how='left', on=['st', 'soc2']); d = d[d._bad.isna()].drop(columns='_bad')
    if unit == 'quarterly':
        d = d.groupby(['st', 'soc2', 'year', 'q'], as_index=False).agg(p=('p', 'mean'), claims=('claims', 'min'))
        if not (isinstance(zeros, str) and zeros == 'cells_only_after'):
            pass
    d = d[d.p > 0]  # zero claimants give p = 0, whose log is undefined: those cells are dropped
    d = d.merge(exposure, on='soc2')
    return d

def fit(d):
    d = d.copy(); d['qt'] = d.year.astype(str) + 'Q' + d.q.astype(str)
    qs = sorted(d.qt.unique())
    I = pd.get_dummies(d.qt).reindex(columns=qs).astype(float)
    X = pd.concat([I.add_prefix('a_'), I.mul(d.llm.values, axis=0).add_prefix('b_')], axis=1)
    m = sm.OLS(np.log(d.p.values), X.values).fit()
    k = len(qs)
    out = pd.DataFrame(dict(quarter=qs, alpha=m.params[:k], beta=m.params[k:], se_beta=m.bse[k:], n=I.sum().values))
    out['value_pct'] = 100 * (np.exp(out.beta) - 1)
    out['year'] = out.quarter.str[:4].astype(int); out['q'] = out.quarter.str[-1].astype(int)
    return out, m
