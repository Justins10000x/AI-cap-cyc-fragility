"""A001 comparison: regenerated results/*.csv (scratch) vs committed results/*.csv (founder's repo).
Reports, per file: identical bytes / same shape+values within tolerance / differences (max abs and rel).
Usage: python a001_compare.py COMMITTED_RESULTS_DIR REGENERATED_RESULTS_DIR"""
import sys, os, hashlib
import numpy as np, pandas as pd
A, B = sys.argv[1], sys.argv[2]
def h(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
rows = []
for f in sorted(os.listdir(A)):
    if not f.endswith('.csv'): continue
    pa, pb = os.path.join(A,f), os.path.join(B,f)
    if not os.path.exists(pb): rows.append((f,'NOT REGENERATED','')); continue
    if os.path.getmtime(pb) < os.path.getmtime(os.path.join(B,'..','src','snapshot.py')) - 1:
        pass
    if h(pa)==h(pb): rows.append((f,'identical','')); continue
    a, b = pd.read_csv(pa), pd.read_csv(pb)
    if a.shape!=b.shape or list(a.columns)!=list(b.columns):
        rows.append((f,'SHAPE/COLUMNS DIFFER',f'{a.shape} vs {b.shape}; cols only committed={sorted(set(a.columns)-set(b.columns))[:5]} only regen={sorted(set(b.columns)-set(a.columns))[:5]}')); continue
    det=[]; worst=0.0
    for c in a.columns:
        x, y = a[c], b[c]
        if x.dtype==bool or y.dtype==bool: x, y = x.astype(str), y.astype(str)
        xn, yn = pd.to_numeric(x, errors='coerce').astype(float), pd.to_numeric(y, errors='coerce').astype(float)
        if xn.notna().sum()>0 and (xn.isna()==x.isna()).all():
            d = (xn-yn).abs(); nanmis = (xn.isna()!=yn.isna()).sum()
            rel = (d/xn.abs().replace(0,np.nan)).max()
            if (d.fillna(0)>1e-9).any() or nanmis:
                det.append(f'{c}: max|d|={d.max():.3g} maxrel={rel:.3g} nan-mismatch={nanmis}'); worst=max(worst, rel if rel==rel else 0)
        else:
            n = (x.astype(str)!=y.astype(str)).sum()
            if n: det.append(f'{c}: {n} text cells differ')
    rows.append((f,'values differ' if det else 'equal values (format only)','; '.join(det)[:600]))
for r in rows: print(' | '.join(r))
