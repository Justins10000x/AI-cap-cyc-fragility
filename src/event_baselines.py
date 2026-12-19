"""
event_baselines.py -- market-implied baselines for event questions (audit acceptance test R018,
audit/r017_r018_acceptance.md). Questions such as "the stock closes 10% lower after its results" get
the option market's own probability, so the forecast record can be scored against the market.

The questions come from forecasts/calendar.csv: a baseline written market_implied(TICKER,down|abs,x)
asks for P(move <= -x) or P(|move| >= x). The move is the close of the first session after the release
against the last close before it.

Method, fixed 12 December 2026, before any event it is used on:
  1. Snapshot. data/options/<date>/<ticker>_options.csv, captured (fetched_utc) during US regular hours
     of the last session before the event, with at least 30% of contracts carrying a live bid. If there
     is none, the baseline is "unavailable". No later snapshot is ever used.
  2. Expiry. The first listed expiry on or after the event session (the session whose close settles
     the question).
  3. Quotes. Options with zero bid, or a spread wider than 50% of mid, are excluded. The discount factor
     D comes from put-call parity, C - P = D (F - K), fitted across strikes. The forward F is the median
     of the per-strike forwards K + (C - P)/D over the 5 strikes nearest the fitted forward (at least 3).
     F stands in for spot, since a snapshot saves no underlying price. It is checked against that
     session's close in data/<ticker>_us_d.csv, and a gap over 1% is flagged (audit session 11).
  4. Smile. The Black-76 implied volatility of each out-of-the-money mid (puts below F, calls at or above
     F). At least 8 strikes must remain within +-30% of F; otherwise the baseline is "unavailable", not
     forced.
  5. Smoothed curve. A cubic smoothing spline of implied volatility against log-moneyness ln(K/F). Each
     point is weighted by 1 / (its quote's half-spread / vega), its width in volatility terms, with
     smoothing s = the number of points. The curve is flat beyond the outermost strikes.
  6. Breeden-Litzenberger. Calls are priced on the smoothed curve over a fine strike grid. The
     risk-neutral CDF of the price at expiry is 1 + (1/D) dC/dK, clipped to be non-decreasing; the
     mass removed is reported.
  7. Event-only part (the standard approximation). The total implied variance to expiry is
     v = ATM vol^2 x T. Subtract the normal variance of the non-event part of the window: the realised
     daily variance of the 21 sessions before the snapshot, times the non-event sessions (the rest of
     the snapshot session by its remaining share, plus the sessions after the event session up to the
     expiry). The remainder, floored at one normal day, is the event variance v_e. The event log-move
     is the expiry log-return rescaled to it, Y = s (X - E[X]) - v_e/2 with s = sqrt(v_e / v). This
     keeps the curve's skew, and assumes the non-event days add a normal shock. The event's share of
     total variance, v_e / v, is reported with each baseline. Under one half (a long expiry, or a small
     event) the baseline is flagged "low reliability" (audit session 11).
  8. P(move <= -x) = P(Y <= ln(1 - x)), and P(|move| >= x) adds P(Y >= ln(1 + x)).
Amendments for releases from 20 Dec 2026 (METHOD_V2_FROM; audit session 15 accepted both; the Micron
and Oracle baselines keep the method above):
  1'. Every snapshot taken during US hours is kept (data/options/<date>/<ticker>_options_<HHMMSS>Z.csv,
     written by fetch_data.py beside the day's main file). The one used is fixed by rule: the last one
     fetched during US hours of the snapshot session, at or before the question's deadline (2 hours
     before the release), with at least 30% live bids. Never the one that fits best.
  3'. Put-call parity is fitted only on strikes within +-30% of the forward (deep in-the-money American
     options carry early-exercise premia that bias parity). The band is centred first on the strike
     where C - P is smallest, then once more on the fitted forward. At least 5 strikes quoted on both
     sides must lie in the band, or the baseline is "unavailable". D is reported every time and flagged
     if outside [0.98, 1.0005]; it is unavailable only if outside (0.5, 1.05).
These are risk-neutral probabilities. They include the premium investors pay for protection, so they
overstate the real-world chance of a fall. They are not adjusted: the baseline is a market price, not
a model. Single-stock options are American; for short-dated out-of-the-money options the early-exercise
premium is small and is ignored. The move is measured from the last close, the distribution from F;
over a few days the gap (interest) is negligible.

    python src/event_baselines.py      # -> results/event_baselines.csv (read by forecasts.py score)
"""
from __future__ import annotations
import glob
import os
import re
import sys
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from scipy.interpolate import UnivariateSpline
from scipy.optimize import brentq
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forecasts as fc                                   # noqa: E402
from market_implied import MAX_REL_SPREAD, MIN_LIVE_SHARE, live, live_share, parity   # noqa: E402

DATA = os.environ.get("DATA_DIR", "data")
OUT = os.path.join("results", "event_baselines.csv")
NY = ZoneInfo("America/New_York")
# NYSE holidays and early closes in the calendar's window (R017 runs to 31 Mar 2027)
HOLIDAYS = {"2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31"}
EARLY_CLOSE = {"2026-11-27": time(13, 0), "2026-12-24": time(13, 0)}
MIN_STRIKES, BAND = 8, 0.30
RV_SESSIONS = 21
MIN_ERR_VOL = 0.002
FWD_STRIKES, MIN_FWD_STRIKES = 5, 3
MAX_FWD_GAP = 0.01
MIN_EVENT_SHARE = 0.5
METHOD_V2_FROM = "2026-12-20T00:00Z"          # releases at or after this use amendments 1' and 3'
PARITY_MIN_STRIKES, D_FLAG, D_HARD = 5, (0.98, 1.0005), (0.5, 1.05)
COUNTER_LEAD = timedelta(hours=2)


# ---------------------------------------------------------------- sessions
def is_session(d: date) -> bool:
    return d.weekday() < 5 and d.isoformat() not in HOLIDAYS


def bounds(d: date) -> tuple:
    """(open, close) of a US regular session, as naive UTC datetimes."""
    to_utc = lambda t: datetime.combine(d, t, NY).astimezone(timezone.utc).replace(tzinfo=None)
    return to_utc(time(9, 30)), to_utc(EARLY_CLOSE.get(d.isoformat(), time(16, 0)))


def step(d: date, k: int) -> date:
    while True:
        d += timedelta(days=k)
        if is_session(d):
            return d


def event_session(release_utc: datetime) -> date:
    """The session whose close first reflects the release: the same day if the release comes before
    that day's close, otherwise the next session."""
    d = release_utc.replace(tzinfo=timezone.utc).astimezone(NY).date()
    if is_session(d) and release_utc < bounds(d)[1]:
        return d
    return step(d, 1)


def sessions_between(a: date, b: date) -> int:
    """Sessions in (a, b]."""
    n, d = 0, a
    while d < b:
        d = step(d, 1)
        n += d <= b
    return n


# ---------------------------------------------------------------- pricing
def black76(F, K, T, sig, D, call):
    sig = np.maximum(sig, 1e-8)
    d1 = (np.log(F / K) + 0.5 * sig ** 2 * T) / (sig * np.sqrt(T))
    d2 = d1 - sig * np.sqrt(T)
    c = D * (F * norm.cdf(d1) - K * norm.cdf(d2))
    return c if call else c - D * (F - K)


def implied_vol(price, F, K, T, D, call) -> float:
    lo, hi = 1e-4, 20.0
    f = lambda s: black76(F, K, T, s, D, call) - price
    try:
        return brentq(f, lo, hi) if f(lo) < 0 < f(hi) else np.nan
    except ValueError:
        return np.nan


def parity_banded(q: pd.DataFrame) -> tuple:
    """(D, F, strikes in the band): put-call parity fitted on strikes within +-BAND of the forward
    (amendment 3'). The band is centred on the strike where C - P is smallest, then on the fitted F."""
    calls = q[q.type == "call"].groupby("strike")["mid"].first()
    puts = q[q.type == "put"].groupby("strike")["mid"].first()
    both = calls.index.intersection(puts.index)
    if len(both) == 0:
        return np.nan, np.nan, 0
    diff = (calls[both] - puts[both]).astype(float)
    k0 = float(diff.abs().idxmin())
    F, D, n = k0 + float(diff[k0]), np.nan, 0
    for _ in range(2):
        inb = [k for k in both if (1 - BAND) * F <= k <= (1 + BAND) * F]
        n = len(inb)
        if n < PARITY_MIN_STRIKES:
            return np.nan, np.nan, n
        slope, icpt = np.polyfit(np.array(inb, dtype=float), diff[inb].values, 1)
        D = -slope
        if not D > 0:
            return np.nan, np.nan, n
        F = icpt / D
    return float(D), float(F), n


def distribution(c: pd.DataFrame, T: float, v2: bool = False) -> dict:
    """Risk-neutral distribution at one expiry from its quotes (method steps 3-6; 3' with v2)."""
    q = live(c)
    extra = {}
    if v2:
        D, F_fit, n_par = parity_banded(q)
        extra = dict(parity_strikes=n_par)
        if n_par < PARITY_MIN_STRIKES:
            return dict(status=f"unavailable: {n_par} strikes quoted on both sides within +-30% of the forward "
                               f"(need {PARITY_MIN_STRIKES})", **extra)
        if not (D == D and D_HARD[0] < D < D_HARD[1]):
            return dict(status=f"unavailable: put-call parity gives D = {D:.4f}", D=D, **extra)
        if not D_FLAG[0] <= D <= D_FLAG[1]:
            extra["d_flag"] = f"D = {D:.4f}, outside [{D_FLAG[0]}, {D_FLAG[1]}]"
    else:
        D, F_fit = parity(q)
        if not (D == D and F_fit == F_fit) or not 0.5 < D <= 1.0 + 1e-6:
            return dict(status="unavailable: put-call parity gives no forward")
    calls = q[q.type == "call"].set_index("strike")["mid"]
    puts = q[q.type == "put"].set_index("strike")["mid"]
    both = calls.index.intersection(puts.index)
    near = sorted(both, key=lambda k: abs(k - F_fit))[:FWD_STRIKES]
    if len(near) < MIN_FWD_STRIKES:
        return dict(status=f"unavailable: {len(near)} strikes quoted on both sides near the money (need {MIN_FWD_STRIKES})")
    F = float(np.median([k + (calls[k] - puts[k]) / D for k in near]))
    otm = q[((q.type == "put") & (q.strike < F)) | ((q.type == "call") & (q.strike >= F))].copy()
    otm = otm[(otm.strike >= (1 - BAND) * F) & (otm.strike <= (1 + BAND) * F)]
    otm["iv"] = [implied_vol(m, F, k, T, D, t == "call") for m, k, t in zip(otm["mid"], otm.strike, otm.type)]
    otm = otm.dropna(subset=["iv"]).sort_values("strike").drop_duplicates("strike")
    if len(otm) < MIN_STRIKES:
        return dict(status=f"unavailable: {len(otm)} usable strikes within +-30% of the forward (need {MIN_STRIKES})",
                    D=D, F=F, n_strikes=len(otm))
    k = np.log(otm.strike.values / F)
    d1 = (-k + 0.5 * otm.iv.values ** 2 * T) / (otm.iv.values * np.sqrt(T))
    vega = D * F * norm.pdf(d1) * np.sqrt(T)
    err = np.maximum((otm.ask.values - otm.bid.values) / 2 / np.maximum(vega, 1e-12), MIN_ERR_VOL)
    spl = UnivariateSpline(k, otm.iv.values, w=1 / err, k=3, s=len(k))
    kmin, kmax = k.min(), k.max()
    curve = lambda x: np.maximum(spl(np.clip(x, kmin, kmax)), 0.01)
    kg = np.linspace(np.log(0.2), np.log(3.0), 8001)
    Kg = F * np.exp(kg)
    C = black76(F, Kg, T, curve(kg), D, True)
    raw = 1 + np.gradient(C, Kg) / D
    raw = np.clip(raw, 0, 1)
    cdf = np.maximum.accumulate(raw)
    removed = float(np.sum(np.maximum(-np.diff(raw), 0)))
    w = np.diff(cdf)
    mean_x = float(np.sum(w * (kg[1:] + kg[:-1]) / 2) + cdf[0] * kg[0] + (1 - cdf[-1]) * kg[-1])
    atm = float(curve(np.array([0.0]))[0])
    return dict(status="ok", D=float(D), F=float(F), fwd_strikes=len(near), n_strikes=len(otm), atm_iv=atm, v_total=atm ** 2 * T,
                k_grid=kg, cdf=cdf, mean_x=mean_x, mass_removed=removed, **extra)


def event_probabilities(dist: dict, v_event: float, x: float) -> dict:
    """P(move <= -x), P(move >= +x) and P(|move| >= x) for the event-only log-move (method steps 7-8)."""
    s = np.sqrt(v_event / dist["v_total"])
    to_k = lambda y: (y + v_event / 2) / s + dist["mean_x"]
    cdf_at = lambda y: float(np.interp(to_k(y), dist["k_grid"], dist["cdf"]))
    down = cdf_at(np.log(1 - x))
    up = 1 - cdf_at(np.log(1 + x))
    return dict(p_down=down, p_up=up, p_abs=down + up)


# ---------------------------------------------------------------- one question
def close_on(ticker: str, day: date, data_dir: str) -> float:
    px = pd.read_csv(os.path.join(data_dir, f"{ticker.lower()}_us_d.csv"), parse_dates=["Date"])
    c = px[px.Date.dt.date == day].Close
    return float(c.iloc[0]) if len(c) else np.nan


def realised_daily_var(ticker: str, before: date, data_dir: str) -> float:
    px = pd.read_csv(os.path.join(data_dir, f"{ticker.lower()}_us_d.csv"), parse_dates=["Date"])
    c = px[px.Date.dt.date < before].sort_values("Date").Close.values[-(RV_SESSIONS + 1):]
    if len(c) < RV_SESSIONS + 1:
        return np.nan
    return float(np.var(np.diff(np.log(c)), ddof=1))


def choose_snapshot(folder: str, ticker: str, start: datetime, end: datetime) -> str | None:
    """Amendment 1': the last snapshot of `ticker` in `folder` fetched within [start, end] (UTC, naive)
    with at least MIN_LIVE_SHARE live bids; None if there is none."""
    best = None
    for p in glob.glob(os.path.join(folder, f"{ticker.lower()}_options*.csv")):
        try:
            c = pd.read_csv(p, usecols=["fetched_utc", "bid"])
            t = datetime.strptime(str(c.fetched_utc.iloc[0]), "%Y-%m-%dT%H:%M:%SZ")
        except Exception:
            continue
        if start <= t <= end and float((c.bid > 0).mean()) >= MIN_LIVE_SHARE and (best is None or t > best[0]):
            best = (t, p)
    return best[1] if best else None


def baseline(qid: str, spec: str, release_utc: str, data_dir: str | None = None,
             now: datetime | None = None) -> dict:
    d = data_dir or DATA
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    m = fc.MARKET_IMPLIED.match(spec)
    ticker, direction, x = m.group(1), m.group(2), float(m.group(3))
    rel = datetime.strptime(release_utc, fc.TIME)
    ev = event_session(rel)
    snap = step(ev, -1)
    o, cl = bounds(snap)
    row = dict(qid=qid, ticker=ticker, direction=direction, x=x, release_utc=release_utc,
               event_session=ev.isoformat(), snapshot_session=snap.isoformat())
    v2 = rel >= datetime.strptime(METHOD_V2_FROM, fc.TIME)
    path = os.path.join(d, "options", snap.isoformat(), f"{ticker.lower()}_options.csv")
    if v2:
        path = choose_snapshot(os.path.join(d, "options", snap.isoformat()), ticker, o, min(cl, rel - COUNTER_LEAD)) or ""
    if not os.path.exists(path):
        row["status"] = ("pending: needs a snapshot during US hours on " + snap.isoformat() if now < cl
                         else f"unavailable: no snapshot during US hours on {snap.isoformat()} (no later one is used)")
        return row
    c = pd.read_csv(path)
    fetched = datetime.strptime(str(c.fetched_utc.iloc[0]), "%Y-%m-%dT%H:%M:%SZ")
    row.update(snapshot=path, fetched_utc=c.fetched_utc.iloc[0], live_share=live_share(c))
    if not o <= fetched <= cl:
        row["status"] = f"unavailable: snapshot taken outside US hours of {snap.isoformat()}"
        return row
    if row["live_share"] < MIN_LIVE_SHARE:
        row["status"] = "unavailable: stale snapshot (few live bids)"
        return row
    exps = sorted(e for e in c.expiration.unique() if date.fromisoformat(str(e)) >= ev)
    if not exps:
        row["status"] = "unavailable: no expiry on or after the event session"
        return row
    e = date.fromisoformat(str(exps[0]))
    T = (bounds(e)[1] - fetched).total_seconds() / 86400 / 365
    dist = distribution(c[c.expiration == exps[0]], T, v2)
    row.update(expiry=e.isoformat(), T_days=T * 365, method="v2" if v2 else "v1",
               **{k: v for k, v in dist.items() if k in ("D", "F", "fwd_strikes", "n_strikes", "atm_iv", "v_total",
                                                          "mass_removed", "parity_strikes")})
    if dist["status"] != "ok":
        row["status"] = dist["status"]
        return row
    close = close_on(ticker, snap, d)
    flags = [dist["d_flag"]] if dist.get("d_flag") else []
    if close == close:
        row["close"], row["forward_gap"] = close, dist["F"] / close - 1
        if abs(row["forward_gap"]) > MAX_FWD_GAP:
            flags.append(f"forward {row['forward_gap']:+.1%} from the session's close")
    else:
        flags.append("forward not yet checked: no close for the snapshot session in the price file")
    dv = realised_daily_var(ticker, snap, d)
    if dv != dv:
        row["status"] = "unavailable: under 21 sessions of prices before the snapshot"
        return row
    frac = min(max((cl - fetched).total_seconds() / (cl - o).total_seconds(), 0.0), 1.0)
    non_event = frac + sessions_between(ev, e)
    v_e = dist["v_total"] - dv * non_event
    floored = v_e < dv
    v_e = max(v_e, dv)
    p = event_probabilities(dist, v_e, x)
    share = v_e / dist["v_total"]
    if share < MIN_EVENT_SHARE:
        flags.append(f"low reliability: the event is {share:.0%} of the expiry's variance")
    if floored:
        flags.append("no event premium: event variance floored at one normal day")
    row.update(daily_var=dv, non_event_sessions=non_event, v_event=v_e, event_sd=np.sqrt(v_e), event_share=share,
               floored=floored, **p, prob=p["p_down"] if direction == "down" else p["p_abs"], status="ok",
               flags="; ".join(flags),
               note="risk-neutral: includes the premium paid for protection, so it overstates falls")
    return row


def run(root: str = ".", data_dir: str | None = None, now: datetime | None = None) -> pd.DataFrame:
    rows = []
    for c in fc.read_calendar(root):
        for q, b in zip(c["qid_list"], c["baseline_list"]):
            if fc.MARKET_IMPLIED.match(b):
                rows.append(baseline(q, b, c["actual_utc"] or c["expected_utc"], data_dir, now))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    R = run()
    os.makedirs("results", exist_ok=True)
    R.to_csv(OUT, index=False)
    cols = [k for k in ("qid", "ticker", "snapshot_session", "expiry", "atm_iv", "event_sd", "event_share", "prob",
                        "status", "flags") if k in R]
    pd.set_option("display.width", 220); pd.set_option("display.max_colwidth", 90)
    print(R[cols].round(4).to_string(index=False) if len(R) else "no market-implied questions in the calendar")
    print(f"wrote {OUT}")
