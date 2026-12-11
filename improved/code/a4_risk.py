"""Action 4: unemployment risk by Eq. S3, p = 4 n_u / (4 n_u + n_e), by state, major group and month.
Two OEWS year rules: A, May of year y serves every month of y; B, May of y serves June y to May y+1.
OEWS files in hand: May 2014 to May 2025, so rule A starts January 2014 and rule B June 2014 (no earlier months).
Writes out/risk_monthly.csv."""
import os
import pandas as pd
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROW = os.environ.get('RAW_DIR', os.path.join(IMP, 'raw'))  # folder holding materials-fetched/ (see README)
cl = pd.read_csv(os.path.join(IMP, 'inputs/claims_major.csv'))
# claims_major.csv covers 2015-01 to 2025-10; rebuild 2014 too for the companion check months? Not needed (gate is 2015 to 2020).
emp = pd.read_csv(os.path.join(IMP, 'inputs/oews_major.csv'))[['year', 'st', 'soc2', 'tot_emp']]
cl['oews_A'] = cl.year
cl['oews_B'] = cl.year.where(cl.month >= 6, cl.year - 1)
for r in 'AB':
    e = emp.rename(columns={'year': f'oews_{r}', 'tot_emp': f'emp_{r}'})
    cl = cl.merge(e, on=[f'oews_{r}', 'st', 'soc2'], how='left')
    cl[f'risk_{r}'] = 4 * cl.claims / (4 * cl.claims + cl[f'emp_{r}'])
cl = cl.sort_values(['st', 'soc2', 'year', 'month'])
cl.to_csv(os.path.join(IMP, 'out/risk_monthly.csv'), index=False)
print('rows', len(cl), '; months', cl[['year', 'month']].drop_duplicates().shape[0], '; states', cl.st.nunique())
print('missing employment: rule A', cl.emp_A.isna().sum(), 'cells; rule B', cl.emp_B.isna().sum())
print('zero-claimant cells', (cl.claims == 0).sum(), '; of them 2020-01 to 2025-10:', ((cl.claims == 0) & (cl.year >= 2020)).sum(),
      'in', cl[(cl.claims == 0) & (cl.year >= 2020)].st.nunique(), 'jurisdictions')
z = cl[(cl.claims == 0) & (cl.year >= 2020)].st.value_counts()
print('  by jurisdiction:', z.to_dict())
print('median risk (rule A) by year:', cl.groupby('year').risk_A.median().round(4).to_dict())
