"""Action 5: data gate against the companion deposit (demoData_unemploymentRisk.csv, unemploymentRisk repository),
2015 to 2020, cell by cell on state, year, month and major group, under both OEWS year rules.
Gate (plan): median ratio within 2 percent of 1 and at least half the cells within 1 percent, else Stop S3.
Also compares the claim counts (column "Unemployment Count") with ours. Writes out/gate_companion.txt and .csv."""
import os
import numpy as np, pandas as pd
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROW = os.environ.get('RAW_DIR', os.path.join(IMP, 'raw'))  # folder holding materials-fetched/ (see README)
c = pd.read_csv(os.path.join(ROW, 'materials-fetched/companion-2026-12-10/demoData_unemploymentRisk.csv'), index_col=0)
c = c.rename(columns={'2SOC': 'soc2', 'Unemployment Risk': 'risk_c', 'Unemployment Count': 'n_c', 'Total Unemployment Rate (%)': 'urate_c'})
r = pd.read_csv(os.path.join(IMP, 'out/risk_monthly.csv'))
c = c[(c.year >= 2015) & (c.year <= 2020)]
m = c.merge(r, on=['st', 'year', 'month', 'soc2'], how='left', indicator=True)
out = []
out.append(f'companion cells 2015 to 2020: {len(c)} ({c.st.nunique()} jurisdictions: missing from the deposit {sorted(set(r.st) - set(c.st))}); matched to ours: {(m._merge == "both").sum()}')
mm = m[m._merge == 'both'].copy()
out.append(f'claim counts: companion equals ours in {(mm.n_c == mm.claims).mean():.4f} of cells ({(mm.n_c == mm.claims).sum()} of {len(mm)})')
res = {}
for rule in 'AB':
    v = mm[mm[f'risk_{rule}'].notna() & (mm[f'risk_{rule}'] > 0) & (mm.risk_c > 0)]
    q = v.risk_c / v[f'risk_{rule}']
    res[rule] = (q.median(), ((q - 1).abs() < 0.01).mean(), len(v))
    out.append(f'rule {rule} (OEWS year: {"May y serves Jan to Dec of y" if rule == "A" else "May y serves June y to May y+1"}): cells {len(v)}; '
               f'median ratio companion/ours {q.median():.4f}; share within 1 percent {((q - 1).abs() < 0.01).mean():.5f}; '
               f'p10 {q.quantile(.1):.4f} p90 {q.quantile(.9):.4f}')
passed = any(abs(md - 1) <= 0.02 and sh >= 0.5 for md, sh, _ in res.values())
out.append(f'GATE (median within 2 percent of 1 and at least half within 1 percent): {"PASS" if passed else "FAIL, Stop S3"}')
# What the companion risk is not: the employment it implies under Eq. S3, E = 4 n (1 - p) / p
mm['E_impl'] = 4 * mm.n_c * (1 - mm.risk_c) / mm.risk_c
v = mm[(mm.risk_c > 0) & (mm.n_c > 0) & mm.emp_A.notna()]
out.append(f'employment implied by the companion risk under Eq. S3, over OEWS TOT_EMP (rule A): median {np.median(v.E_impl / v.emp_A):.1f}, '
           f'p10 {np.quantile(v.E_impl / v.emp_A, .1):.1f}, p90 {np.quantile(v.E_impl / v.emp_A, .9):.1f}')
d = v.groupby(['st', 'soc2', 'year']).E_impl.agg(lambda x: x.max() / x.min())
out.append(f'within a state, group and year (one OEWS value under Eq. S3) the implied employment varies by a median factor of {d.median():.2f} (max/min over months)')
lc, lo = np.log(v.risk_c), np.log(v.risk_A)
out.append(f'correlation of log risk, companion vs ours: pooled {np.corrcoef(lc, lo)[0, 1]:.3f}')
ex = mm[(mm.st == 'OH') & (mm.soc2 == 15) & (mm.year == 2020) & mm.month.isin([1, 4, 7])]
out.append('example, Ohio, computer and mathematical (15), 2020: month, claims (both), companion risk, ours (rule A)')
for _, e in ex.iterrows():
    out.append(f'  {int(e.month)}: {int(e.n_c)} {e.risk_c:.6f} {e.risk_A:.6f}')
open(os.path.join(IMP, 'out/gate_companion.txt'), 'w').write('\n'.join(out) + '\n')
mm.drop(columns='_merge').to_csv(os.path.join(IMP, 'out/gate_companion.csv'), index=False)
print('\n'.join(out))
