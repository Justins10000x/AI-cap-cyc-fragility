"""
history.py -- would analogues of our warning lights have seen past downturns coming?

RULES WRITTEN 4 DECEMBER 2026, BEFORE ANY SIGNAL WAS SCORED. The author knows the broad history
(2000-02, 2008-09), so this is not a blind test; fixing the rules in code before computing any
score is the discipline that is possible.

EVENTS (defined mechanically from the data, 1986 onward):
  capex     IT capex downturn: first quarter in which business investment in information-processing
            equipment (BEA, nominal, FRED Y033RC1Q027SBEA) is below its level 4 quarters earlier,
            after at least 4 quarters of year-on-year growth. Dated to the quarter's last month.
  supplier  chip-supplier contraction: first month in which US semiconductor production (Fed
            industrial production, IPG3344S, 3-month average) is below a year earlier, after at
            least 12 months of growth.
  equity    Nasdaq bear: a peak followed by a fall of 30% or more; a bear ends once the index is 50%
            above its low, after which a new peak is sought. Dated to the peak's month.

ANALOGUE SIGNALS (monthly, evaluated at month-ends):
  A1 orders_tech      new orders for computers & electronic products (A34SNO), 3-month sum below the
                      same 3 months a year earlier                       ~ T1 capex guidance cut
  A2 orders_core      the same for core capital goods (NEWORDER)        ~ T1, broader
  A3 supplier_decel   semiconductor production growth (3-month average, year on year) below half of
                      its highest value in the previous 12 months (which must be positive)
                                                                          ~ T2 TSMC growth slowing
  A4 credit           Moody's Baa minus 10-year Treasury spread (monthly average) at least 1.0
                      percentage point above its lowest level in the previous 12 months  ~ T6
  A5 earnings_squeeze corporate profits after tax below a year earlier while IT investment is still
                      above a year earlier (quarterly, carried to the quarter's last month)  ~ E1
  A6 capex_decel      IT investment growth (year on year) below half of its highest value in the
                      previous 8 quarters (which must be positive)          ~ the accelerator
  ANY3                three or more of A1-A6 on at once (of those with data)

SCORING (for each signal and each event type):
  episode     a trip that starts after at least 6 months off
  hit         an episode starts in the 24 months before the event (lead = months from the first
              such start to the event)
  late        no episode before, but one starts within 12 months after the event
  missed      neither
  false alarm an episode with no event from 12 months before it to 24 months after it (episodes whose
              24 months have not yet passed are "open" and not judged)
  time on     share of months the signal is on (a signal on all the time warns of everything)
  skill       hit rate minus false-alarm share
  null test   circular shifts of each signal (2,000, at least 24 months), keeping its persistence;
              p = share of shifted signals with skill at least as high; Benjamini-Hochberg q across
              all signal x event pairs

LIMITS: FRED serves today's revised data, not what was known at the time (real-time vintages are
in ALFRED, not used here), so signals built on revised series (A1, A2, A5, A6 and the capex events)
look better than they would have in real time; Baa spreads and the Nasdaq are not revised. Few
events (4-6 per type since 1986), so every rate here is a small-sample description, not an
estimate with a tight error. Publication lags (about a month for orders and production, two for
profits) are ignored.
"""
from __future__ import annotations
import os
import numpy as np, pandas as pd

DATA = os.environ.get("DATA_DIR", "data")
START = "1986-01-31"
FILES = {"ipe": "hist_invest_info_equipment.csv", "semis": "hist_ip_semiconductors.csv",
         "nasdaq": "hist_nasdaq.csv", "orders_tech": "hist_orders_computers_electronics.csv",
         "orders_core": "hist_orders_core_capex.csv", "baa": "hist_baa_spread.csv",
         "profits": "hist_corporate_profits.csv"}
LEAD_WINDOW, LATE_WINDOW, FALSE_BACK, FALSE_FWD, GAP = 24, 12, 12, 24, 6


def load(name: str) -> pd.Series:
    s = pd.read_csv(os.path.join(DATA, FILES[name]), parse_dates=[0], index_col=0).iloc[:, 0]
    return pd.to_numeric(s, errors="coerce").dropna().rename(name)


def month_end(idx) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(idx).to_period("M").to_timestamp("M")


def mshift(t, k: int) -> pd.Timestamp:
    """The month-end k months from t. Month arithmetic, not DateOffset: DateOffset moves a 28th or
    30th to the 28th or 30th of the target month, which is not its month-end, so a window bound
    could miss an event dated at a 31st (found by the R003 harness, 9 Dec 2026)."""
    return (pd.Timestamp(t).to_period("M") + k).to_timestamp("M")


def to_monthly_q(s: pd.Series) -> pd.Series:
    """Quarterly series dated at quarter start -> value at the quarter's last month-end."""
    q = s.copy()
    q.index = (pd.PeriodIndex(q.index, freq="Q").to_timestamp(how="end")).to_period("M").to_timestamp("M")
    return q


def first_after_run(cond: pd.Series, run: int) -> list:
    """Dates where cond turns True after at least `run` consecutive False (and non-missing) values."""
    c = cond.dropna().astype(bool)
    out = []
    for i in range(run, len(c)):
        if c.iloc[i] and not c.iloc[i - run:i].any():
            out.append(c.index[i])
    return out


# ------------------------------------------------------------------ events
def capex_events(ipe: pd.Series) -> list:
    g = ipe.pct_change(4, fill_method=None)
    c = (g < 0).where(g.notna())
    starts = []
    for i in range(4, len(c)):
        if c.iloc[i] is True or c.iloc[i] == 1:
            prev = c.iloc[i - 4:i]
            if prev.notna().all() and not prev.astype(bool).any():
                starts.append(c.index[i])
    return list(to_monthly_q(pd.Series(1.0, index=pd.DatetimeIndex(starts))).index)   # quarter's last month


def supplier_events(semis: pd.Series) -> list:
    g = semis.rolling(3).mean().pct_change(12, fill_method=None)
    return list(month_end(first_after_run((g < 0).where(g.notna()), 12)))


def equity_events(px: pd.Series, fall: float = .30, recover: float = .50) -> list:
    peaks, pk, pkd, in_bear, trough = [], px.iloc[0], px.index[0], False, None
    for d, v in px.items():
        if not in_bear:
            if v > pk:
                pk, pkd = v, d
            elif v <= (1 - fall) * pk:
                in_bear, trough = True, v
                peaks.append(pkd)
        else:
            trough = min(trough, v)
            if v >= (1 + recover) * trough:
                in_bear, pk, pkd = False, v, d
    return list(month_end(peaks))


# ------------------------------------------------------------------ signals
def signals(d: dict) -> pd.DataFrame:
    idx = pd.date_range(START, d["nasdaq"].index.max(), freq="ME")
    out = pd.DataFrame(index=idx)

    def m(s):
        s = s.copy(); s.index = month_end(s.index)
        return s.groupby(level=0).last().reindex(idx)

    for k in ("orders_tech", "orders_core"):
        o = m(d[k]).rolling(3).sum()
        out[k] = (o < o.shift(12)).where(o.notna() & o.shift(12).notna())
    sg = m(d["semis"]).rolling(3).mean().pct_change(12, fill_method=None)
    pk = sg.shift(1).rolling(12).max()
    out["supplier_decel"] = ((sg < pk / 2) & (pk > 0)).where(sg.notna() & pk.notna())
    baa = d["baa"].resample("ME").mean().reindex(idx)
    lo = baa.shift(1).rolling(12).min()
    out["credit"] = (baa >= lo + 1.0).where(baa.notna() & lo.notna())
    prof, ipe = d["profits"], d["ipe"]
    sq = ((prof < prof.shift(4)) & (ipe > ipe.shift(4))).where(prof.shift(4).notna() & ipe.shift(4).notna())
    out["earnings_squeeze"] = to_monthly_q(sq.astype(float)).reindex(idx).ffill(limit=2)
    gi = ipe.pct_change(4, fill_method=None)
    pki = gi.shift(1).rolling(8).max()
    dec = ((gi < pki / 2) & (pki > 0)).where(gi.notna() & pki.notna())
    out["capex_decel"] = to_monthly_q(dec.astype(float)).reindex(idx).ffill(limit=2)
    base = ["orders_tech", "orders_core", "supplier_decel", "credit", "earnings_squeeze", "capex_decel"]
    on = out[base].astype(float)
    out["any3"] = (on.sum(axis=1) >= 3).where(on.notna().sum(axis=1) >= 3)
    return out


# ------------------------------------------------------------------ scoring
def score(sig: pd.Series, events: list) -> dict:
    s = sig.dropna()
    if s.empty:
        return {}
    starts = first_after_run(s.astype(float) == 1, GAP)
    lo, hi = s.index.min(), s.index.max()
    ev = [e for e in events if mshift(lo, LEAD_WINDOW) <= e <= hi]
    leads, late, missed = [], [], []
    for e in ev:
        before = [t for t in starts if mshift(e, -LEAD_WINDOW) <= t <= e]
        after = [t for t in starts if e < t <= mshift(e, LATE_WINDOW)]
        if before:
            leads.append((e, (e.to_period("M") - min(before).to_period("M")).n))
        elif after:
            late.append(e)
        else:
            missed.append(e)
    near = lambda t: any(mshift(t, -FALSE_BACK) <= e <= mshift(t, FALSE_FWD) for e in events)
    closed = lambda t: mshift(t, FALSE_FWD) <= hi      # its 24-month window has fully passed
    false = [t for t in starts if closed(t) and not near(t)]
    open_ = [t for t in starts if not closed(t) and not near(t)]
    return dict(n_events=len(ev), hits=len(leads), late=len(late), missed=len(missed),
                median_lead=float(np.median([l for _, l in leads])) if leads else np.nan,
                leads="; ".join(f"{e:%Y-%m} {l}m" for e, l in leads),
                late_events="; ".join(f"{e:%Y-%m}" for e in late), missed_events="; ".join(f"{e:%Y-%m}" for e in missed),
                episodes=len(starts) - len(open_), false_alarms=len(false), false_dates="; ".join(f"{t:%Y-%m}" for t in false),
                open_episodes="; ".join(f"{t:%Y-%m}" for t in open_),
                time_on=float(s.astype(float).mean()), sample=f"{lo:%Y-%m} to {hi:%Y-%m}")


def skill(r: dict) -> float:
    """Hit rate minus false-alarm share: rewards warning before events, penalises crying wolf."""
    if not r or r["n_events"] == 0 or r["episodes"] == 0:
        return np.nan
    return r["hits"] / r["n_events"] - r["false_alarms"] / r["episodes"]


def _starts_idx(v: np.ndarray, run: int) -> np.ndarray:
    """Integer positions where v turns 1 after at least `run` zeros (v has no missing values)."""
    on = v == 1
    c = np.concatenate([[0], np.cumsum(on)])
    i = np.arange(run, len(v))
    return i[on[i] & (c[i] - c[i - run] == 0)]


def _fast_skill(v: np.ndarray, ev_pos: np.ndarray, ev_in: np.ndarray) -> tuple[float, int]:
    st = _starts_idx(v, GAP)
    if len(st) == 0 or len(ev_in) == 0:
        return np.nan, 0
    d = ev_in[:, None] - st[None, :]                       # event minus start, in months
    hits = int(np.sum(((d >= 0) & (d <= LEAD_WINDOW)).any(axis=1)))
    da = ev_pos[:, None] - st[None, :]
    near = ((da >= -FALSE_BACK) & (da <= FALSE_FWD)).any(axis=0)   # event from 12m before to 24m after
    closed = st + FALSE_FWD <= len(v) - 1
    false = int(np.sum(~near & closed))
    judged = int(np.sum(near | closed))                            # open episodes are not judged yet
    if judged == 0:
        return np.nan, hits
    return hits / len(ev_in) - false / judged, hits


def null_test(sig: pd.Series, events: list, n: int = 2000, seed: int = 0) -> dict:
    """Circular-shift test: slide the signal's on/off history by a random number of months (at least
    24 from the original), keeping its persistence and time on, and re-score. p = share of shifts
    scoring at least as well as the real signal (by skill, and by hits)."""
    s = sig.dropna()
    obs = score(s, events)
    rng = np.random.default_rng(seed)
    L = len(s)
    if L < 72:
        return dict(skill=skill(obs), p_skill=np.nan, p_hits=np.nan)
    per = s.index.to_period("M")
    pos = lambda e: (e.to_period("M") - per[0]).n
    ev_pos = np.array([pos(e) for e in events])
    lo, hi = s.index.min(), s.index.max()
    ev_in = np.array([pos(e) for e in events if mshift(lo, LEAD_WINDOW) <= e <= hi])
    v = (s.values.astype(float) == 1).astype(int)
    f_obs, _ = _fast_skill(v, ev_pos, ev_in)
    assert np.isclose(f_obs, skill(obs), equal_nan=True), "fast scorer disagrees with score()"
    out = np.array([_fast_skill(np.roll(v, k), ev_pos, ev_in) for k in rng.integers(24, L - 24, n)])
    sk, ht = out[:, 0], out[:, 1]
    return dict(skill=skill(obs), null_skill_mean=float(np.nanmean(sk)),
                p_skill=float((np.sum(sk >= skill(obs)) + 1) / (n + 1)),
                p_hits=float((np.sum(ht >= obs["hits"]) + 1) / (n + 1)))


def run(n_null: int = 2000) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    d = {k: load(k) for k in FILES}
    ev = {"capex": [e for e in capex_events(d["ipe"]) if e >= pd.Timestamp(START)],
          "supplier": [e for e in supplier_events(d["semis"]) if e >= pd.Timestamp(START)],
          "equity": [e for e in equity_events(d["nasdaq"]) if e >= pd.Timestamp(START)]}
    S = signals(d)
    rows = []
    for name in S.columns:
        for et, events in ev.items():
            r = score(S[name], events)
            if r:
                rows.append(dict(signal=name, event=et, **r, **null_test(S[name], events, n_null)))
    R = pd.DataFrame(rows)
    from psy_v3 import benjamini_hochberg
    bh = benjamini_hochberg(dict(enumerate(R.p_skill.values)))
    R["q_skill"] = [bh[i][1] for i in range(len(R))]
    return R, ev, S


if __name__ == "__main__":
    R, ev, S = run()
    os.makedirs("results", exist_ok=True)
    R.to_csv("results/history_scores.csv", index=False)
    S.to_csv("results/history_signals.csv")
    for k, v in ev.items():
        print(f"{k} events since 1986: " + ", ".join(f"{e:%Y-%m}" for e in v))
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80)
    print()
    print(R[["signal", "event", "n_events", "hits", "late", "missed", "median_lead", "episodes",
             "false_alarms", "time_on", "skill", "null_skill_mean", "p_skill", "q_skill", "p_hits"]].round(3).to_string(index=False))
    print()
    print(R[["signal", "event", "leads", "late_events", "missed_events", "false_dates"]].to_string(index=False))
    now = S.dropna(how="all").iloc[-1]
    print(f"\nlatest month ({S.index[-1]:%Y-%m}), last available reading of each signal:")
    for c in S.columns:
        x = S[c].dropna()
        print(f"  {c}: {'ON' if len(x) and x.iloc[-1] == 1 else 'off'} (as of {x.index[-1]:%Y-%m})" if len(x) else f"  {c}: n/a")
