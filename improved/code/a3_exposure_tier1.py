"""Action 3: tier 1 group exposure. Parses Table S1 (923 detailed occupations) and Table S2 (22 group means) from the
text of the paper (v2), computes Eq. S2 (equal-weighted mean by major group) and checks it against Table S2.
Writes inputs/table_s1.csv, inputs/table_s2.csv, inputs/exposure_tier1.csv."""
import os, re, sys
import pandas as pd
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TXT = sys.argv[1]  # the paper's supplement as text (see README)
L = open(TXT).read().split('\n')
s = next(i for i, l in enumerate(L) if l.startswith('Table S1: Average LLM exposure by detailed'))
e = next(i for i, l in enumerate(L) if l.startswith('Table S2: Average LLM exposure by major'))
code = re.compile(r'^\d\d-\d{4}\.\d\d$'); val = re.compile(r'^[01]\.\d{3}$'); num = re.compile(r'^\d+$')
rows, i = [], s
while i < e:
    if code.match(L[i]):
        c, j, title = L[i], i + 1, []
        while not val.match(L[j]): title.append(L[j]); j += 1
        assert num.match(L[j + 1]), (i, L[j + 1])
        rows.append(dict(soc6=c, title=' '.join(title), llm=float(L[j]), n_tasks=int(L[j + 1]), txt_line=i + 1)); i = j + 2
    else: i += 1
s1 = pd.DataFrame(rows); s1['soc2'] = s1.soc6.str[:2].astype(int)
s1.to_csv(os.path.join(IMP, 'inputs/table_s1.csv'), index=False)
# Table S2: code line, title lines, value, count
k = e; t2 = []
while len(t2) < 22:
    if re.match(r'^\d\d$', L[k]) and k > e + 8:
        j, title = k + 1, []
        while not val.match(L[j]): title.append(L[j]); j += 1
        t2.append(dict(soc2=int(L[k]), title=' '.join(title), llm_printed=float(L[j]), n_printed=int(L[j + 1]))); k = j + 2
    else: k += 1
s2 = pd.DataFrame(t2); s2.to_csv(os.path.join(IMP, 'inputs/table_s2.csv'), index=False)
g = s1.groupby('soc2').agg(llm=('llm', 'mean'), n=('llm', 'size')).reset_index()
m = g.merge(s2, on='soc2', how='outer')
m['diff'] = m.llm.round(3) - m.llm_printed
m['abs_raw_diff'] = (m.llm - m.llm_printed).abs()
print('Table S1 rows parsed:', len(s1), '; groups:', s1.soc2.nunique())
print(m[['soc2', 'title', 'llm', 'llm_printed', 'n', 'n_printed', 'diff']].to_string(index=False))
ok_mean = (m['diff'].abs() < 1e-9).sum(); ok_n = (m.n == m.n_printed).sum()
print(f'CHECK Table S2: means equal to printed 3 decimals in {ok_mean} of {len(m)}; counts equal in {ok_n} of {len(m)}; largest raw gap {m.abs_raw_diff.max():.5f}')
m[['soc2', 'title', 'llm', 'n', 'llm_printed', 'n_printed']].to_csv(os.path.join(IMP, 'inputs/exposure_tier1.csv'), index=False)
