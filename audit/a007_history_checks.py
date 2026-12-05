"""A007: checks on History v1 (src/history.py) from its own outputs and the snapshot's FRED files.
Run from a scratch repo root after `python src/history.py` (snapshot 20261202).
 1. Were all signals off in the 12 months before the March 2000 Nasdaq peak? When did each come back?
 2. The q-values for the H-lights as the script produces them (to compare with WATCHLIST/watchlist.py text).
 3. The 'now' growth figures quoted in RESULTS_history_v1.md / README, recomputed independently
    (no committed script prints them).
 4. Mechanical coupling: which signals are built from the same series that defines the capex events."""
import pandas as pd
S = pd.read_csv("results/history_signals.csv", index_col=0, parse_dates=True)
R = pd.read_csv("results/history_scores.csv")
print("1. max of each signal, 1999-03 to 2000-03 (0/False = off throughout):")
print(S.loc["1999-03-31":"2000-03-31"].astype(float).max().to_string())
print("   first month back on after 2000-03:")
print(S.loc["2000-04-30":"2001-12-31"].apply(lambda c: c[c == 1].index.min()).to_string())
print("\n2. q_skill by signal and event (H1 orders_core, H2 credit, H3 capex_decel, H4 earnings_squeeze):")
print(R.pivot(index="signal", columns="event", values="q_skill").round(3).to_string())
def L(f):
    s = pd.read_csv("data/" + f, parse_dates=[0], index_col=0).iloc[:, 0]
    return pd.to_numeric(s, errors="coerce").dropna()
print("\n3. latest readings:")
for f, lab in (("hist_orders_core_capex.csv", "core orders, 3m sum y/y"), ("hist_orders_computers_electronics.csv", "tech orders, 3m sum y/y")):
    s = L(f); r = s.rolling(3).sum(); print(f"   {lab} {s.index[-1]:%Y-%m}: {(r.iloc[-1] / r.shift(12).iloc[-1] - 1):+.1%}")
s = L("hist_ip_semiconductors.csv"); r = s.rolling(3).mean(); print(f"   chip production, 3m avg y/y {s.index[-1]:%Y-%m}: {(r.iloc[-1] / r.shift(12).iloc[-1] - 1):+.1%}")
for f, lab in (("hist_invest_info_equipment.csv", "IT equipment investment y/y"), ("hist_corporate_profits.csv", "corporate profits y/y")):
    s = L(f); print(f"   {lab} {s.index[-1]:%Y-%m}: {s.pct_change(4, fill_method=None).iloc[-1]:+.1%}")
b = L("hist_baa_spread.csv").resample("ME").mean(); print(f"   Baa spread, monthly mean {b.index[-1]:%Y-%m}: {b.iloc[-1]:.2f} (12-month low before it {b.iloc[-13:-1].min():.2f})")
print("\n4. coupling (from the code): capex events = hist_invest_info_equipment y/y < 0;"
      " capex_decel (H3) = the same series' y/y growth below half its 8-quarter high;"
      " earnings_squeeze (H4) requires the same series' y/y growth > 0. The circular-shift null"
      " moves the signal but not this structural link, so p/q for those two signals against capex events are optimistic.")
