"""Action 1: inventory of the inputs. Reads the OEWS state workbooks and ar203.csv,
writes out/inventory.txt and inputs/oews_major.csv (state x major group x year employment)."""
import glob, os, sys
import pandas as pd
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROW = os.environ.get('RAW_DIR', os.path.join(IMP, 'raw'))  # folder holding materials-fetched/ (see README)
lines = []
rows = []
fips = {}
for f in sorted(glob.glob(os.path.join(IMP, 'inputs/oews/oesm*st/state_M*_dl.xlsx'))):
    xl = pd.ExcelFile(f)
    sh = xl.sheet_names[0]
    df = xl.parse(sh, dtype=str)
    df.columns = [c.strip().upper() for c in df.columns]
    year = int(os.path.basename(f)[7:11])
    lines.append(f"OEWS {os.path.basename(f)} sheets={xl.sheet_names} rows={len(df)}")
    lines.append(f"  columns: {list(df.columns)}")
    at = 'AREA_TYPE' if 'AREA_TYPE' in df.columns else None
    if at: lines.append(f"  area type values: {df[at].value_counts().to_dict()}")
    gcol = 'OCC_GROUP' if 'OCC_GROUP' in df.columns else ('O_GROUP' if 'O_GROUP' in df.columns else None)
    lines.append(f"  group column: {gcol}; values: {df[gcol].value_counts().to_dict()}")
    if 'ST' in df.columns:
        fips.update(dict(zip(df['AREA'].str.zfill(2), df['ST'])))
    df['STX'] = df['AREA'].astype(str).str.zfill(2).map(fips)  # state from the FIPS area code (2014 file gives the pairs)
    stcol = 'STX'
    maj = df[df[gcol].str.lower() == 'major']
    lines.append(f"  major rows: {len(maj)}; distinct major codes: {sorted(maj['OCC_CODE'].str[:2].unique())}; areas: {maj[stcol].nunique()}")
    lines.append(f"  TOT_EMP non-numeric values among major rows: {sorted(set(v for v in maj['TOT_EMP'] if not str(v).replace('.','').isdigit()))}")
    for _, r in maj.iterrows():
        rows.append(dict(year=year, st=r[stcol], area_title=r['AREA_TITLE'] if 'AREA_TITLE' in df.columns else r['STATE'], soc2=int(r['OCC_CODE'][:2]),
                         tot_emp=pd.to_numeric(r['TOT_EMP'], errors='coerce')))
emp = pd.DataFrame(rows)
emp.to_csv(os.path.join(IMP, 'inputs/oews_major.csv'), index=False)
lines.append(f"oews_major.csv: {len(emp)} rows; states by year: {emp.groupby('year').st.nunique().to_dict()}")
lines.append(f"  missing TOT_EMP (state, group, year) cells: {emp.tot_emp.isna().sum()}")
ar = pd.read_csv(os.path.join(ROW, 'materials-fetched/eta203-2026-12-10/ar203.csv'), dtype={'c1': str})
lines.append(f"ar203.csv rows={len(ar)} columns={list(ar.columns)}")
lines.append(f"  rptdate range {ar.rptdate.min()} to {ar.rptdate.max()}; states ({ar.st.nunique()}): {sorted(ar.st.unique())}")
lines.append(f"  c1 (sample or population) values: {ar.c1.value_counts().to_dict()}")
lines.append(f"  absent from the file though in the data map: c92 (Military Specific), c93 (INA occupation)")
open(os.path.join(IMP, 'out/inventory.txt'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
