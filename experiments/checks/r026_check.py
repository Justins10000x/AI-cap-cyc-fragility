"""Research's independent check of audit/a026_base_rates.py (R026), 20 Dec 2026: the SMH and HY base rates
recomputed, then the SMH rate split by the volatility regime a window starts in. Read-only.
    python experiments/checks/r026_check.py"""
import numpy as np, pandas as pd
H = 130
px = pd.read_csv("data/smh_us_d.csv", parse_dates=["Date"]).set_index("Date").Close.dropna()
v = px.values
vol63 = np.log(px).diff().rolling(63).std() * np.sqrt(252)
rows = []
for i in range(0, len(v) - H, 5):
    w = v[i:i + H + 1]
    rows.append((px.index[i], vol63.iloc[i], (w / np.maximum.accumulate(w) - 1).min()))
r = pd.DataFrame(rows, columns=["start", "vol", "mdd"])
print(f"SMH n {len(r)}: >=25% {np.mean(r.mdd <= -0.25):.3f}, >=40% {np.mean(r.mdd <= -0.40):.3f}; "
      f"non-overlapping (every 26th) n {len(r.iloc[::26])}: {np.mean(r.iloc[::26].mdd <= -0.25):.3f}, {np.mean(r.iloc[::26].mdd <= -0.40):.3f}")
hi = r[r.vol > 0.45]
post = hi[hi.start.dt.year >= 2003]
print(f"starts with 63-day vol > 45%: n {len(hi)}: >=25% {np.mean(hi.mdd <= -0.25):.3f}, >=40% {np.mean(hi.mdd <= -0.40):.3f}; "
      f"after 2002 n {len(post)}: >=25% {np.mean(post.mdd <= -0.25):.3f}; current 63-day vol {vol63.iloc[-1]:.3f}")
h = pd.read_csv("data/hy_spread.csv"); h = h[pd.to_numeric(h.iloc[:, 1], errors="coerce").notna()]
hv = h.iloc[:, 1].astype(float).values
k = [hv[i + 1:i + H + 1].max() >= 4.5 for i in range(0, len(hv) - H, 5) if hv[i] < 4.0]
print(f"HY starts below 4.0%: n {len(k)}, max >= 4.5% {np.mean(k):.3f} (FRED serves {h.iloc[0, 0]} to {h.iloc[-1, 0]} only)")
