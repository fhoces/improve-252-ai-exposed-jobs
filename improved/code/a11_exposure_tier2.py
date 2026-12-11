"""Action 11: tier 2 exposure from the task labels of Eloundou et al. (full_labelset.tsv, their public file; the copy on
the disk under row 143's improvement inputs, sha256 094378905e1f...). Eq. S1: e_tau in {0, 0.5, 1} averaged over an
occupation's tasks (variants: the file's beta column, from the GPT-4 rubric 1 label, E1 = 1, E2 = 0.5, E0 = 0; the
alternative-rubric label; the human label), then Eq. S2 by major group. Checks against Table S1 (923 values and task
counts) and Table S2 (22 means, printed three decimals). Writes inputs/exposure_tier2.csv (the variant that passes, if any)
and out/a11_check.txt."""
import os, sys
import numpy as np, pandas as pd
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = sys.argv[1]  # full_labelset.tsv of Eloundou et al. (see README)
f = pd.read_csv(F, sep='\t', index_col=0)
s1 = pd.read_csv(os.path.join(IMP, 'inputs/table_s1.csv')); s2 = pd.read_csv(os.path.join(IMP, 'inputs/table_s2.csv'))
beta = {'E0': 0.0, 'E1': 1.0, 'E2': 0.5}
f['e_beta_col'] = f['beta']
f['e_gpt4'] = f.gpt4_exposure.map(beta); f['e_gpt4_alt'] = f.gpt4_exposure_alt_rubric.map(beta); f['e_human'] = f.human_labels.map(beta)
out = [f'full_labelset.tsv: {len(f)} task rows, {f["O*NET-SOC Code"].nunique()} occupations; duplicate (code, task id) rows: {f.duplicated(["O*NET-SOC Code", "Task ID"]).sum()}',
       f'beta column equals the GPT-4 label mapped E1=1, E2=0.5, E0=0 in {(f.e_beta_col == f.e_gpt4).mean():.4f} of rows']
best = None
for v in ['e_gpt4', 'e_gpt4_alt', 'e_human']:
    o = f.groupby('O*NET-SOC Code').agg(llm6=(v, 'mean'), n=(v, 'size')).reset_index().rename(columns={'O*NET-SOC Code': 'soc6'})
    m = s1.merge(o, on='soc6', how='left')
    d6 = (m.llm6.round(3) - m.llm).abs()
    g = m.groupby('soc2').agg(llm=('llm6', 'mean'), nd=('llm6', 'size')).reset_index().merge(s2, on='soc2')
    d2 = (g.llm.round(3) - g.llm_printed).abs()
    ok2 = int((d2 < 1e-9).sum()); ok2b = int(((g.llm - g.llm_printed).abs() <= 0.002).sum())
    out.append(f'{v}: Table S1 occupations found {m.llm6.notna().sum()} of 923; values equal at 3 decimals {int((d6 < 1e-9).sum())}; '
               f'task counts equal {int((m.n == m.n_tasks).sum())}; largest gap {d6.max():.3f}. Table S2: {ok2} of 22 at printed digits, {ok2b} of 22 within 0.002; largest gap {(g.llm - g.llm_printed).abs().max():.4f}')
    if best is None or ok2 > best[0]: best = (ok2, v, g)
ok2, v, g = best
passed = ok2 == 22
out.append(f'TIER 2 {"PASSES" if passed else "FAILS"} with {v} ({ok2} of 22 at the printed digits)')
if passed:
    g[['soc2', 'title', 'llm', 'nd', 'llm_printed']].to_csv(os.path.join(IMP, 'inputs/exposure_tier2.csv'), index=False)
open(os.path.join(IMP, 'out/a11_check.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
