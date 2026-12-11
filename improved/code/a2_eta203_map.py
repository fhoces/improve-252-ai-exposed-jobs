"""Action 2: the ETA 203 occupation columns, from the DOL data map (ET Handbook 402, table ar203, PDF pages 5 and 6,
inputs/eta203_datamap/4024c6.pdf). Writes inputs/eta203_colmap.csv and inputs/claims_major.csv, prints the sum check."""
import os
import pandas as pd
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROW = os.environ.get('RAW_DIR', os.path.join(IMP, 'raw'))  # folder holding materials-fetched/ (see README)
COLMAP = [  # column, major SOC, title as printed in the data map
    ('c70', 11, 'Management'), ('c71', 13, 'Business and Financial Operations'), ('c72', 15, 'Computer and Math'),
    ('c73', 17, 'Architecture and Engineering'), ('c74', 19, 'Life, Physical and Social Sciences'),
    ('c75', 21, 'Community and Social Services'), ('c76', 23, 'Legal'), ('c77', 25, 'Education, Training and Library'),
    ('c78', 27, 'Arts, Design, Entertainment, Sport and Media'), ('c79', 29, 'Healthcare Practitioner and Technical'),
    ('c80', 31, 'Healthcare Support'), ('c81', 33, 'Protective Services'), ('c82', 35, 'Food Preparation and Serving Related'),
    ('c83', 37, 'Building and Grounds Cleaning and Maintenance'), ('c84', 39, 'Personal Care and Services'),
    ('c85', 41, 'Sales and Related'), ('c86', 43, 'Office and Administrative Support'), ('c87', 45, 'Farming, Fishing and Forestry'),
    ('c88', 47, 'Construction and Extraction'), ('c89', 49, 'Installation, Maintenance and Repair'), ('c90', 51, 'Production'),
    ('c91', 53, 'Transportation and Material Moving'),
    # c92 Military Specific (55) and c93 INA are in the data map but not in ar203.csv
]
cm = pd.DataFrame(COLMAP, columns=['column', 'soc2', 'title'])
cm.to_csv(os.path.join(IMP, 'inputs/eta203_colmap.csv'), index=False)
ar = pd.read_csv(os.path.join(ROW, 'materials-fetched/eta203-2026-12-10/ar203.csv'), dtype={'c1': str})
ar['date'] = pd.to_datetime(ar.rptdate)
print('duplicate (st, rptdate):', ar.duplicated(['st', 'rptdate']).sum())
occ = [c for c, _, _ in COLMAP]
ar['occ_sum'] = ar[occ].sum(axis=1)
ar['tot_sex'] = ar[['c2', 'c3', 'c4']].sum(axis=1)
ar['tot_age'] = ar[['c12', 'c13', 'c14', 'c15', 'c16', 'c17', 'c18', 'c19', 'c20']].sum(axis=1)
w = ar[(ar.date >= '2015-01-01') & (ar.date <= '2025-10-31') & ~ar.st.isin(['PR', 'VI'])].copy()
w['share'] = w.occ_sum / w.tot_sex
print('2015-01 to 2025-10, 51 jurisdictions: rows', len(w), '; sex total equals age total in', (w.tot_sex == w.tot_age).mean().round(4), 'of rows')
print('occupation sum / sex total: median', round(w.share.median(), 4), '; p10', round(w.share.quantile(.1), 4), '; p90', round(w.share.quantile(.9), 4),
      '; share of rows within 5 percent of 1:', ((w.share - 1).abs() < .05).mean().round(3))
ex = w[(w.st == 'OH') & (w.rptdate == '2019-03-31')].iloc[0]
print('example OH 2019-03-31: occupation sum', ex.occ_sum, 'total (sex)', ex.tot_sex)
print('rows where occupation sum is under 80 percent of total, by state (top 12):')
print(w[w.share < .8].st.value_counts().head(12).to_dict())
print('months per state in window:', w.groupby('st').size().describe().to_dict())
long = w.melt(id_vars=['st', 'rptdate', 'date', 'c1'], value_vars=occ, var_name='column', value_name='claims').merge(cm[['column', 'soc2']])
long['year'] = long.date.dt.year; long['month'] = long.date.dt.month
long[['st', 'year', 'month', 'soc2', 'claims', 'c1']].sort_values(['st', 'year', 'month', 'soc2']).to_csv(os.path.join(IMP, 'inputs/claims_major.csv'), index=False)
print('claims_major.csv rows', len(long))
