"""
booms.py -- how often does a spending boom end in a cut of 20% or more? A check on event C, which both chats priced by judgement (research 0.25, audit 0.20).

C: the five's combined quarterly capex is 20% or more below the same quarter a year earlier, in any quarter from 2027 Q1 to 2028 Q4 (HYPOTHESES.md).
Rules fixed on 28 December 2026 (experiments/log.csv X067, X068), before part 1 was run and BEFORE THE DATA FOR PART 2 EXISTED HERE.

PART 1, on data we hold. The giants' own history: a floor, because it holds no bust.
  a  Combined capex of the five by calendar quarter since all five report it. Whole years of quarter-to-quarter growth are redrawn (so seasons stay in place), 50,000 paths from the latest
     quarter to 2028 Q4. Average growth set four ways: as in history; to analysts' path (reported/capex_forecasts.csv: 1,100 in 2027, then +6% and +12% in 2028); none after 2026.
     Shown: the share of paths where C happens.
  b  The five one at a time: every quarter whose last four quarters are 1.5 times or more those of two years before; did any of the next eight quarters fall 20% or more on the year?
     Quarters in a row are one episode.
  c  How far below analysts' 2028 path spending would have to be for C to happen in the middle of 2028.

PART 2, on data to be downloaded (python3 src/fetch_data.py --only booms --sec-contact ...). No company or series is picked by hand.
  d  Companies. Every US filer's yearly capital spending, 2009 to 2025 (SEC frames; PaymentsToAcquirePropertyPlantAndEquipment, or PaymentsToAcquireProductiveAssets for a filer that never uses the
     first). BOOM: 1bn or more in the year, and at least twice the year two years before. CUT: 20% or more below the year before, in either of the next two years. Boom years 2011 to 2023.
     Every boom year counts; errors are clustered by company. Shown beside it: cuts of 10% or more; booms of 3 times; 10bn or more; booms two years running, as now; the same rate without a
     boom; and companies that vanish before two years are up, as a line of their own.
  e  Groups of five. C is about five companies added up, and one can offset another. 20,000 random groups of five from the same boom year, spending added up, same test.
     Random companies share less than five rivals in one race do, so (e) is a low guess for C and (d) a high one. THE OUTSIDE RANGE FOR C IS (e) TO (d).
  f  Types of investment. Every quarterly, current-dollar, seasonally adjusted series for a type of US private nonresidential fixed investment in FRED's GDP release, chosen by its title, lowest level
     only. BOOM: the last four quarters 1.5 times or more those of two years before. CUT: as in C, any of the next eight quarters 20% or more below a year earlier. A run of boom quarters is one
     episode, dated at its start; a new one needs eight quarters without a boom. Also at 2 times, and from 1985 on (the 1970s booms are partly inflation).
  Yearly data hide short cuts: a quarter 20% down can sit in a year 10% down. So the 10% line in (d) and (e) is shown beside the 20% line, and (f) is on C's own terms.

CORRECTION, 28 December, after the first run of part 1 and before part 2's data. The first run took the average of all growth since 2017, 2026's surge included, out of swings drawn from 2018 to 2025
only. So its paths fell short of analysts' totals (1,067 for 2028 against 1,166), and it gave 0.38 and 0.25. The swings are now centred on the years they are drawn from: rule (a) asks for paths that
average analysts' totals. Lines marked "added" were chosen after seeing results: the path in the newest press consensus, swings three quarters as wide, and how far the five move together.

PART 2, SECOND VERSION, 29 December, after the audit's A064. When this was written the SEC files had not arrived (the download failed), and the FRED files had, but only their TITLES had been read.
  d, e  The MAIN line is now a yearly fall of 10%, not 20%: C needs one quarter 20% down, and on part 1's own paths the yearly fall that is as common as C is 8% to 14%. THE OUTSIDE RANGE FOR C IS READ
        FROM IT. The 20% line stays, beside it.
        Each year takes the first tag, else the second (Amazon, Nvidia and others changed tags). Where both exist they differ by up to 6%, so a boom is left out if a change across the switch lands
        within 6 points of the line. A company that cuts to zero has made a cut; it hasn't vanished.
        Added: results by boom year; the lowest and highest with any one year left out. "Three times" is marked as the closest to today (the five are at 3.34 times two years before).
  f     The MAIN count starts where ours will stand: a boom that has run nine quarters without a 20% cut; is there one in the next eight? My first version, from the first boom quarter, is beside it.
        Lowest level is now judged by a title's parts, because FRED names one branch in several ways. A series marked DISCONTINUED is left out: it is "equipment and software", the sum of others here.
        Every series that fits is saved from now on, and the choice is made here.
  AFTER SEEING (f), 29 December: a boom whose eight quarters aren't over, but which has already had its cut, now counts as a yes (it can't become a no). It was left out before. One case: factory building,
        2024 Q4. The registered count, finished windows only, is shown beside it. Lines marked "added" were chosen after seeing results.
  THIRD ROUND, 29 December, after the audit's A069 and still before any SEC file had arrived:
        - Double filers: where two filers report the same figure in the same year at least twice, one is kept (parents and subsidiaries file the same accounts).
        - (e) gets a range: the companies are redrawn, not just the groups, 300 times; the middle nine in ten are shown.
        - A certain cut counts even if the other year sits too near the line to say.
        - (f) is read with Kaplan-Meier, which takes finished and unfinished booms fairly. Counting an unfinished one only when its cut has come, as I did, can only push the share up.
  ADDED after seeing (d) and (e), 31 December. The registered lines take every boom, including those already over, and ours has another big year planned:
        - groups whose next year grew by 20% or more: a fall in the year after that? (audit A076) With the same range.
        - the same for single companies; and single companies by size.
  Expected, before any value was read: single companies 0.55 to 0.60, groups of five 0.35 to 0.40, types 0.3, all on the main lines. That would put our 0.25 below the range.

WHAT IT CAN AND CAN'T DO. It gives the outside view: what happened to spending like this, not to this spending. No odds move before 7 February. If 0.25 lies outside the range, the next registered
forecast of C needs a stated reason.

    python3 src/booms.py own       -> results/booms_own.csv        (part 1)
    python3 src/booms.py outside   -> results/booms_outside.csv    (part 2, needs data/booms/)
"""
from __future__ import annotations
import json
import os
import re
import sys

import numpy as np
import pandas as pd

import circular_funding as cf
from hyperscalers import CAPEX_TAG, NAMES

DATA = os.environ.get("DATA_DIR", "data")
CUT, HORIZON = 0.20, 8
ANALYSTS = {"analysts, +6% in 2028": (1100.0, 1166.0), "analysts, +12% in 2028": (1100.0, 1232.0)}        # $bn for 2027 and 2028
NEWEST = (1080.0, 1190.0)                  # added: consensus in the press, 1 December 2026 (+10% in 2028)
TAGS = ("PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets")
YEARS = range(2009, 2026)


# ------------------------------------------------------------------ part 1: the giants themselves
def giants() -> pd.DataFrame:
    """Quarterly capex in $bn, one column a company, by calendar quarter"""
    out = {}
    for c, t in CAPEX_TAG.items():
        q = cf.quarterly(cf.load_facts(os.path.join(DATA, f"{c}_companyfacts.json")), t) / 1e9
        q.index = pd.PeriodIndex(q.index, freq="Q"); out[NAMES[c]] = q[~q.index.duplicated()]
    return pd.DataFrame(out)


def happens(levels: np.ndarray, cut: float = CUT) -> np.ndarray:
    """levels: paths x quarters, the first four being the year before the window. Does any later quarter sit `cut` or more below the same quarter a year earlier?"""
    return (levels[:, 4:] / levels[:, :-4] <= 1 - cut + 1e-12).any(axis=1)


def paths(total: pd.Series, aim: tuple | float | None, n: int = 50_000, seed: int = 28, width: float = 1.0) -> np.ndarray:
    """From the last quarter (a third quarter) to 2028 Q4. aim: None for history's own average growth, a number for a steady one, or (2027, 2028) totals that the paths must average.
    Returns levels for 2026 Q1 to 2028 Q4."""
    g = np.log(total).diff().dropna()
    years = [y for y in sorted(set(g.index.year)) if (g.index.year == y).sum() == 4]
    block, fourth = np.array([g[g.index.year == y].to_numpy() for y in years]), g[g.index.quarter == 4].to_numpy()
    r, mean, season = np.random.default_rng(seed), block.mean(), block.mean(axis=0)
    swing = lambda x, usual: usual + width * (x - usual) - mean                   # the season stays whole; only a year's departure from it is narrowed
    shocks = np.column_stack([swing(r.choice(fourth, n), season[3])] + [swing(block[r.integers(0, len(block), n)], season) for _ in range(2)])
    known = total[total.index >= pd.Period("2026Q1")].to_numpy()
    assert len(known) == 3 and total.index[-1] == pd.Period("2026Q3"), "written for a start in 2026 Q3"
    go = lambda m: known[-1] * np.exp(np.cumsum(shocks + np.asarray(m), axis=1))
    if isinstance(aim, tuple):
        from scipy.optimize import brentq
        a = brentq(lambda x: go([x] * 9)[:, 1:5].sum(axis=1).mean() - aim[0], -1, 1)                       # 2026 Q4 and 2027
        k = brentq(lambda x: go([a] * 5 + [x] * 4)[:, 5:].sum(axis=1).mean() - aim[1], -1, 1)               # 2028
        steady = [a] * 5 + [k] * 4
    else:
        steady = [mean if aim is None else aim] * 9
    return np.column_stack([np.tile(known, (n, 1)), go(steady)])


def growth_to(total: pd.Series, y27: float, y28: float) -> list:
    """Steady growth rates that make 2027 and 2028 add up to those totals"""
    from scipy.optimize import brentq
    last = float(total.iloc[-1]); year = lambda start, g: sum(start * np.exp(g * k) for k in range(1, 5))
    a = brentq(lambda g: year(last * np.exp(g), g) - y27, -1, 1)                # five quarters at a: 2026 Q4, then the four of 2027
    b = brentq(lambda g: year(last * np.exp(5 * a), g) - y28, -1, 1)
    return [a] * 5 + [b] * 4


def episodes(q: pd.Series, boom: float, cut: float = CUT, horizon: int = HORIZON, gap: int = HORIZON) -> list:
    """(first boom quarter, was there a cut in the next eight quarters?) for each run of quarters whose last four are `boom` times those of two years before"""
    q = q.dropna(); four = q.rolling(4).sum(); on = (four / four.shift(8) >= boom)
    yoy, out, last_on = q / q.shift(4) - 1, [], None
    for i, (t, v) in enumerate(on.items()):
        if not v:
            continue
        if last_on is None or i - last_on > gap:
            if i + horizon < len(q):
                out.append((t, bool((yoy.iloc[i + 1:i + 1 + horizon] <= -cut + 1e-12).any())))
            else:
                out.append((t, None))                                            # not enough quarters yet
        last_on = i
    return out


def own() -> pd.DataFrame:
    G = giants(); T = G.dropna().sum(axis=1); T = T[T.index <= pd.Period("2026Q3")]
    yoy = T / T.shift(4) - 1
    print(f"the five together, {T.index[0]} to {T.index[-1]}: {T.iloc[-1]:.0f}bn in the latest quarter, {yoy.iloc[-1]:+.0%} on the year; lowest growth {yoy.min():+.0%} ({yoy.idxmin()}); quarters {len(T)}")
    rows = []
    for name, m in {"growth as in history": None, **ANALYSTS, "no growth after 2026 Q3": 0.0}.items():
        L = paths(T, m)
        rows.append(dict(test="a. five together", case=name, chance=float(happens(L).mean()), chance_10=float(happens(L, 0.10).mean()), mean_2027=float(L[:, 4:8].sum(axis=1).mean()), mean_2028=float(L[:, 8:].sum(axis=1).mean())))
    for name, m, width in (("added: newest consensus, +10% in 2028", NEWEST, 1.0), ("added: +6% in 2028, swings 3/4 as wide", ANALYSTS["analysts, +6% in 2028"], .75),
                           ("added: +12% in 2028, swings 3/4 as wide", ANALYSTS["analysts, +12% in 2028"], .75)):
        L = paths(T, m, width=width)
        rows.append(dict(test="a. five together", case=name, chance=float(happens(L).mean()), chance_10=float(happens(L, 0.10).mean()), mean_2027=float(L[:, 4:8].sum(axis=1).mean()), mean_2028=float(L[:, 8:].sum(axis=1).mean())))
    Y = G / G.shift(4) - 1
    for a, z in (("2018Q3", "2022Q4"), ("2023Q1", "2026Q3")):
        k = Y.loc[a:z].corr(method="spearman").to_numpy(); rows.append(dict(test="added: average link between the five's growth", case=f"{a} to {z}", chance=float(k[np.triu_indices(5, 1)].mean())))
    for c in G:
        for t, x in episodes(G[c], 1.5):
            rows.append(dict(test="b. one at a time", case=f"{c} {t}", chance=np.nan if x is None else float(x)))
    for name, v in ANALYSTS.items():
        a, b = (lambda g: (g[0], g[5]))(growth_to(T, *v)); path = float(T.iloc[-1]) * np.exp(np.cumsum([a] * 5 + [b] * 4))
        rows.append(dict(test="c. shortfall needed, 2028 Q2", case=name, chance=1 - 0.8 * path[2] / path[6]))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ part 2: everyone else
def company_years(folder: str) -> pd.DataFrame:
    """cik x year, $bn: the first tag in each year it exists, else the second. attrs["switched"]: True where a year's tag isn't the year before's"""
    got = {t: {} for t in TAGS}
    for t in TAGS:
        for y in YEARS:
            for r in json.load(open(os.path.join(folder, f"{t}_CY{y}.json")))["data"]:
                got[t].setdefault(r["cik"], {})[y] = r["val"] / 1e9
    a, b = (pd.DataFrame(got[t]).T.reindex(columns=list(YEARS)) for t in TAGS)
    p = a.combine_first(b).reindex(columns=list(YEARS)); p = p.drop(index=doubles(p)); first = a.reindex(p.index).notna()
    p.attrs["switched"] = (first != first.shift(1, axis=1)) & p.notna() & p.shift(1, axis=1).notna()
    return p


def doubles(p: pd.DataFrame, least: float = 0.1) -> list:
    """Filers to leave out because another reports the same figure (100m or more) in the same year at least twice, and in at least half of the years that both report (audit A070: big companies report whole
    millions, so strangers can share a figure in two years). The one with more years stays; then the lower number. A subsidiary with slightly smaller figures than its parent isn't found"""
    x = p.stack(); x = x[x >= least]; same = {}
    for (_, _), g in x.groupby([x.index.get_level_values(1), x]):
        ids = sorted(g.index.get_level_values(0))
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                same[a, b] = same.get((a, b), 0) + 1
    years, out = p.notna().sum(axis=1), set()
    big = p.where(p >= least).notna()
    for a, b in sorted((a, b) for (a, b), n in same.items() if n >= 2 and 2 * n >= (big.loc[a] & big.loc[b]).sum()):
        if a not in out and b not in out:
            out.add(b if years[a] >= years[b] else a)
    return sorted(out)


def boom_years(p: pd.DataFrame, times: float = 2.0, least: float = 1.0, running: bool = False, boom: bool = True) -> pd.DataFrame:
    """One row a boom company-year, with the yearly changes of the next two years (nan: no figure). switch1, switch2: that change crosses a change of tag"""
    rows, sw = [], p.attrs.get("switched")
    for y in range(2011, 2024):
        now, before = p[y], p[y - 2]
        on = (now >= least) & (before > 0) & ((now >= times * before) if boom else True)
        if running:
            on &= (y - 3 in p) and (p[y - 1] >= times * p[y - 3]) & (p[y - 3] > 0)
        for c in p.index[on]:
            a, b, d = p.at[c, y], p.at[c, y + 1], p.at[c, y + 2]
            rows.append(dict(cik=c, year=y, level=a, next=b, after=d, one=b / a - 1, two=d / b - 1 if b > 0 else np.nan,
                             switch1=bool(sw.at[c, y + 1]) if sw is not None else False, switch2=bool(sw.at[c, y + 2]) if sw is not None else False))
    return pd.DataFrame(rows)


def judged(b: pd.DataFrame, cut: float) -> pd.Series:
    """1 a cut within two years, 0 none, nan can't say. A cut in the first year counts even if the company is gone in the second"""
    near = lambda x, s: s & ((x + cut).abs() < 0.06)
    c1, c2 = b.one <= -cut + 1e-12, b.two <= -cut + 1e-12
    n1, n2 = near(b.one, b.switch1), near(b.two, b.switch2)
    out = pd.Series(np.nan, index=b.index)
    out[b.one.notna() & b.two.notna()] = 0.0
    out[n1 | n2] = np.nan                            # too near the line to say ...
    out[(c1 & ~n1) | (c2 & ~n2)] = 1.0               # ... unless the other year's cut is certain (audit A069)
    return out


def rate(b: pd.DataFrame, cut: float = CUT) -> tuple:
    """(share cut among those seen for two years, standard error clustered by company, how many, vanished or unclear)"""
    hit = judged(b, cut); gone = int(hit.isna().sum()); hit = hit.dropna(); m = hit.mean()
    e = (hit - m).groupby(b.cik[hit.index]).sum()
    return float(m), float(np.sqrt((e ** 2).sum()) / len(hit)), len(hit), gone


def groups(b: pd.DataFrame, size: int = 5, n: int = 20_000, seed: int = 28) -> np.ndarray:
    """Worst yearly change of `size` boom companies of the same year added up"""
    s = b[(b.next >= 0) & (b.after >= 0)]; r = np.random.default_rng(seed)
    by = {y: g[["level", "next", "after"]].to_numpy() for y, g in s.groupby("year") if len(g) >= 2 * size}
    ys = list(by); w = np.array([len(by[y]) for y in ys], float); out = []
    for y in r.choice(len(ys), n, p=w / w.sum()):
        a, c, d = by[ys[y]][r.choice(len(by[ys[y]]), size, replace=False)].sum(axis=0); out.append(min(c / a, d / c) - 1)
    return np.array(out)


def still_growing(b: pd.DataFrame, cut: float, grew: float = 0.20, size: int = 5, n: int = 20_000, seed: int = 28) -> tuple:
    """Added: among groups whose next year grew by `grew` or more, the share that fell by `cut` in the year after; and how many groups that is"""
    s = b[(b.next >= 0) & (b.after >= 0)]; r = np.random.default_rng(seed)
    by = {y: g[["level", "next", "after"]].to_numpy() for y, g in s.groupby("year") if len(g) >= 2 * size}
    ys = list(by); w = np.array([len(by[y]) for y in ys], float); hit = seen = 0
    for y in r.choice(len(ys), n, p=w / w.sum()):
        a, c, d = by[ys[y]][r.choice(len(by[ys[y]]), size, replace=False)].sum(axis=0)
        if c >= (1 + grew) * a:
            seen += 1; hit += d <= (1 - cut) * c
    return (hit / seen if seen else np.nan), seen


def groups_range(b: pd.DataFrame, cut: float, draws: int = 300, seed: int = 29) -> tuple:
    """The middle nine in ten of the groups' share when the companies themselves are redrawn, each with all its boom years"""
    r = np.random.default_rng(seed); ids = b.cik.unique(); by = {c: g for c, g in b.groupby("cik")}; out = []
    for k in range(draws):
        out.append((groups(pd.concat([by[c] for c in r.choice(ids, len(ids))]), n=2_000, seed=k) <= -cut).mean())
    return float(np.quantile(out, .05)), float(np.quantile(out, .95))


def kaplan_meier(cases: list) -> float:
    """cases: (quarters watched, quarter of the cut or None). Chance of a cut within the window, taking unfinished cases fairly"""
    stay = 1.0
    for q in sorted({c for _, c in cases if c is not None}):
        at_risk = sum((c if c is not None else seen) >= q for seen, c in cases)
        stay *= 1 - sum(c == q for _, c in cases) / at_risk
    return 1 - stay


def is_type(title: str) -> bool:
    """A type of private nonresidential fixed investment in current dollars"""
    t = title.lower()
    return "nonresidential" in t and "fixed investment" in t and ":" in t and not re.search(r"\breal\b|index|percent|contribution|net |change|per capita|share|deflator|government|consumption of", t)


def after_nonresidential(title: str) -> str:
    return title.lower().split("nonresidential", 1)[-1].strip(" :")


def parts(title: str) -> list:
    return [x.strip().replace(" and software", "") for x in after_nonresidential(title).split(":")]


def lowest_level(titles: list) -> list:
    """Drop a title whose last part is an earlier part of another's (Equipment goes, Equipment: Computers stays), the total, a second title for the same thing, and discontinued sums (audit A064)"""
    live = [t for t in titles if after_nonresidential(t) and "discontinued" not in t.lower()]
    above, out, seen = {x for t in live for x in parts(t)[:-1]}, [], set()
    for t in live:
        if parts(t)[-1] not in above and tuple(parts(t)) not in seen:
            out.append(t); seen.add(tuple(parts(t)))
    return out


def stages(q: pd.Series, boom: float, cut: float = CUT, running: int = 9, horizon: int = HORIZON) -> list:
    """(quarter, was there a cut in the next eight?) for each boom that has run `running` quarters in a row without one, as ours will have by the end of 2026 (audit A064)"""
    q = q.dropna(); four = q.rolling(4).sum(); on = (four / four.shift(8) >= boom).to_numpy(); fell = ((q / q.shift(4) - 1) <= -cut + 1e-12).to_numpy()
    out, k = [], 0
    for i, t in enumerate(q.index):
        k = k + 1 if on[i] and not fell[i] else 0
        if k == running:
            hit = bool(fell[i + 1:i + 1 + horizon].any()); out.append((t, hit if hit or i + horizon < len(q) else None))
    return out


def wait(q: pd.Series, t, cut: float = CUT) -> float:
    """Quarters from t to the first quarter `cut` or more below the year before; nan if it never came"""
    y = q / q.shift(4) - 1; y = y[(y.index > t) & (y <= -cut + 1e-12)]
    return float((y.index[0] - t).n) if len(y) else np.nan


def companies(folder: str) -> list:
    """Rules (d) and (e)"""
    p, rows = company_years(folder), []
    add = lambda test, case, m, se="", n="", gone="": rows.append(dict(test=test, case=case, share=m, error=se, n=n, vanished=gone))
    main = boom_years(p)
    for case, b in (("doubled in two years, 1bn or more", main), ("three times (closest to today)", boom_years(p, times=3.0)), ("10bn or more", boom_years(p, least=10.0)),
                    ("two boom years running", boom_years(p, running=True)), ("no boom needed", boom_years(p, boom=False))):
        for cut in (.1, .2):
            add("d. companies", ("MAIN: " if b is main and cut == .1 else "") + f"{case}; year down {cut:.0%}", *rate(b, cut))
    for cut in (.1, .2):
        left = {y: rate(main[main.year != y], cut)[0] for y in sorted(main.year.unique())}
        for word, f in (("lowest", min), ("highest", max)):
            y = f(left, key=left.get); add("d. one boom year left out", f"{word}, without {y}; year down {cut:.0%}", left[y])
    for y, g in main.groupby("year"):
        add("d. by boom year", str(y), *rate(g, .1))
    g = groups(main)
    for cut in (.1, .2):
        lo, hi = groups_range(main, cut)
        add("e. groups of five", ("MAIN: " if cut == .1 else "") + f"year down {cut:.0%}", float((g <= -cut).mean()), f"{lo:.2f} to {hi:.2f}", len(g))
    r = np.random.default_rng(29); ids = main.cik.unique(); by = {c: x for c, x in main.groupby("cik")}
    for cut in (.1, .2):
        m, k = still_growing(main, cut)
        d = [still_growing(pd.concat([by[c] for c in r.choice(ids, len(ids))]), cut, n=2_000, seed=i)[0] for i in range(300)]
        add("e. added: groups whose next year grew 20% or more", f"the year after down {cut:.0%}", m, f"{np.nanquantile(d, .05):.2f} to {np.nanquantile(d, .95):.2f}", k)
        on = main[(main.one >= .2) & main.two.notna()]
        add("d. added: companies whose next year grew 20% or more", f"the year after down {cut:.0%}", float((on.two <= -cut).mean()), "", len(on))
    for lo, hi in ((1, 2), (2, 4), (4, 1e9)):
        add("d. added: by size", f"{lo} to {hi:.0f}bn; year down 10%" if hi < 1e9 else f"{lo}bn or more; year down 10%", *rate(main[(main.level >= lo) & (main.level < hi)], .1))
    return rows


def types(folder: str) -> list:
    """Rule (f)"""
    names, rows = pd.read_csv(os.path.join(folder, "types.csv")), []
    names = names[names.title.isin(lowest_level(list(names.title)))].drop_duplicates("title").set_index("id").title
    T = {}
    for i, t in names.items():
        x = pd.to_numeric(pd.read_csv(os.path.join(folder, "types", f"{i}.csv"), index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
        x.index = pd.PeriodIndex(x.index, freq="Q"); T[after_nonresidential(t)] = x
    print(f"{len(T)} types: " + "; ".join(f"{k} from {x.index[0]}" for k, x in T.items()))
    for how, f in (("after nine boom quarters", stages), ("from the first boom quarter (my first version)", episodes)):
        for case, times, since in (("1.5 times in two years", 1.5, "1947Q1"), ("2 times", 2.0, "1947Q1"), ("1.5 times, from 1985", 1.5, "1985Q1")):
            ep = [(k, t, x) for k, s in T.items() for t, x in f(s, times) if x is not None and t >= pd.Period(since)]
            share = float(np.mean([x for *_, x in ep])) if ep else np.nan
            if f is stages:                                                      # every boom that got this far, finished or not
                all_ = [(k, t) for k, s in T.items() for t, _ in f(s, times) if t >= pd.Period(since)]
                seen = [(min(HORIZON, (T[k].index[-1] - t).n), wait(T[k], t)) for k, t in all_]
                share = kaplan_meier([(n, int(w) if w <= HORIZON else None) for n, w in seen]) if seen else np.nan
            rows.append(dict(test="f. types of investment", case=("MAIN: " if f is stages and case == "1.5 times in two years" else "") + f"{how}, {case}", share=share, error="", n=len(all_) if f is stages else len(ep), vanished=""))
            if f is stages and case == "1.5 times in two years":
                done = [x for k, t, x in ep if t + HORIZON <= T[k].index[-1]]
                rows.append(dict(test="f. types of investment", case="as registered: finished windows only", share=float(np.mean(done)), error="", n=len(done), vanished=""))
                rows += [dict(test="f. added: quarters from then to the first 20% fall", case=f"{k} {t}", share=wait(T[k], t), error="", n="", vanished="") for k, t, x in sorted(ep, key=lambda e: e[1])]
            if case == "1.5 times in two years":
                rows += [dict(test=f"f. each: {how}", case=f"{k} {t}", share=float(x), error="", n="", vanished="") for k, t, x in sorted(ep, key=lambda e: e[1])]
    any_, now = [], {}
    for k, s in T.items():
        y = (s / s.shift(4) - 1 <= -CUT + 1e-12).to_numpy(); any_ += [y[i + 1:i + 1 + HORIZON].any() for i in range(12, len(s) - HORIZON)]
        four = s.rolling(4).sum(); now[k] = four / four.shift(8)
    rows.append(dict(test="f. added: any quarter at all, boom or not", case="a 20% fall in the next eight quarters", share=float(np.mean(any_)), error="", n=len(any_), vanished=""))
    for k, r in now.items():
        rows.append(dict(test="f. added: growth over two years, times", case=f"{k}: highest 1996Q1 to 2001Q2", share=float(r["1996Q1":"2001Q2"].max()), error="", n="", vanished=""))
        rows.append(dict(test="f. added: growth over two years, times", case=f"{k}: {r.index[-1]}", share=float(r.iloc[-1]), error="", n="", vanished=""))
    return rows


def outside(folder: str | None = None) -> pd.DataFrame:
    folder = folder or os.path.join(DATA, "booms"); rows = []
    if os.path.exists(os.path.join(folder, f"{TAGS[0]}_CY{YEARS[0]}.json")):
        rows += companies(folder)
    else:
        print("no company figures yet: python3 src/fetch_data.py --only booms")
    return pd.DataFrame(rows + types(folder))


if __name__ == "__main__":
    which = sys.argv[1]
    d = own() if which == "own" else outside()
    d.to_csv(f"results/booms_{which}.csv", index=False, float_format="%.3f"); print(d.round(3).to_string(index=False))
