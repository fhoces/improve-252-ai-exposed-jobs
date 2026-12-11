"""Parse Table S3 (zero-claimant months by group and jurisdiction, January 2020 to October 2025) and set each printed
column against our zero counts from ar203.csv of 2026-12-10. Writes inputs/table_s3.csv and out/table_s3_columns.txt."""
import os, re, sys
import pandas as pd
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = open(sys.argv[1]).read().split('\n')  # the paper's supplement as text (see README)
s = next(i for i, l in enumerate(L) if l.startswith('Table S3: Missing data'))
cols = L[s + 7:s + 17]
rows, i, g = [], s + 17, 0
while g < 22:
    mm = re.search(r'\((\d\d)\)$', L[i])
    if mm:
        for st, v in zip(cols, L[i + 1:i + 11]): rows.append(dict(soc2=int(mm.group(1)), st_label=st, zero_months=int(v)))
        i += 11; g += 1
    else: i += 1
t = pd.DataFrame(rows); t.to_csv(os.path.join(IMP, 'inputs/table_s3.csv'), index=False)
r = pd.read_csv(os.path.join(IMP, 'out/risk_monthly.csv'))
z = r[(r.claims == 0) & (r.year >= 2020)].groupby(['st', 'soc2']).size().rename('ours').reset_index()
P = t.pivot(index='soc2', columns='st_label', values='zero_months')
O = z.pivot(index='soc2', columns='st', values='ours').reindex(P.index).fillna(0).astype(int)
out = [f'Table S3 parsed: {t.soc2.nunique()} groups x {len(cols)} columns {cols}; total {t.zero_months.sum()} zero months (text: 2,901)',
       f'ours, same window: {int(O.values.sum())} zero months in {O.shape[1]} jurisdictions {list(O.columns)}',
       'printed column -> our column with the smallest sum of absolute differences over the 22 groups (and the difference under the printed label):']
for c in cols:
    d = {o: int((P[c] - O[o]).abs().sum()) for o in O.columns}
    nz = P[c].sum() > 0
    b = min(d, key=d.get)
    out.append(f'  {c}: best ours {b} (diff {d[b]}); under its own label {d.get(c, int(P[c].abs().sum()))}; printed total {P[c].sum()}')
open(os.path.join(IMP, 'out/table_s3_columns.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
