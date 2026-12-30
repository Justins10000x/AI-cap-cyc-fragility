"""
unpaid_bills.py -- equipment received but not yet paid for. Does it give early notice of a cut in spending (event C)?

Why it might: capital spending in the accounts is cash paid. When a company stops ordering, deliveries stop first and the unpaid pile shrinks, while cash still goes out for what has already come.
Rules fixed on 29 December 2026 (experiments/log.csv X071), before any relation was computed. Seen before: how many quarters each company reports; SpaceX's 11.8bn and CoreWeave's 9.8bn and 11.8bn.

  data      CapitalExpendituresIncurredButNotYetPaid in SEC company facts: the pile on the last day of the period. If the three-month and year-to-date figures for one day differ, it isn't a pile, and the
            script stops. Microsoft doesn't report it; Amazon only in four periods.
  A  now    for every builder that reports it: the pile, the pile a year before, and how many weeks of spending it is (13 x pile / the quarter's cash spending).
  B  test   MAIN: Meta, the only one with a long history (from 2014). x = pile over the quarter's spending, less its average over the four quarters before. y = growth on the year in the NEXT quarter's spending
            less this quarter's growth on the year. Spearman correlation; chance by shifting one series round the other (every shift of 4 quarters or more). One quarter ahead is the main line; two and four
            quarters ahead beside it. Then the same for Oracle, Alphabet and CoreWeave, where at least eight pairs exist.
  C  cuts   each time spending was first 20% or more below the year before: what the pile's growth on the year was in that quarter and in each of the four before it.

  It becomes a light only if B's main line is positive with a chance under 5% AND the sign holds in at least two of the other three. A lead of one quarter would still be small.
  DEPARTURE, made when the script stopped and before any relation was computed: until its filings of 2019 Meta used this tag for the CHANGE in the pile (minus 26m in March 2017; 363m for 2017, later
  given as 882m). So Meta is read from filings of 2019 on, which start at the end of 2017: about 30 pairs, not 50. While finding this I saw Meta's piles up to 2021.
  Amazon's quarterly figures are changes and its yearly ones the pile, so its pile is the last year-end plus the changes since (reported/building_by_hand.csv; added 31 December).
  ADDED after seeing B, because spending sits on both sides (a low quarter makes the pile look big and the next quarter look like a rebound): the main line with this quarter's growth held fixed, and the
        same test on a pile that never changes. The audit did this separately (A073), and also found a pile with no knowledge as high as the real one in 3% of 'invented' histories.
  Expected: about +0.3 one quarter ahead, nothing at four; the pile falls one quarter before spending does.

    python3 src/unpaid_bills.py      -> results/unpaid_bills.csv
"""
from __future__ import annotations
import os

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import circular_funding as cf
from hyperscalers import CAPEX_TAG

DATA = os.environ.get("DATA_DIR", "data")
TAG, PPE = "CapitalExpendituresIncurredButNotYetPaid", "PaymentsToAcquirePropertyPlantAndEquipment"
WHO = {"meta": "Meta", "orcl": "Oracle", "googl": "Alphabet", "crwv": "CoreWeave", "spcx": "SpaceX", "census_iren": "IREN", "census_cifr": "Cipher", "census_wulf": "TeraWulf"}
SINCE = {"meta": "2019-01-01"}             # filings before this used the tag for a change, not a pile
TESTED = ("meta", "orcl", "googl", "crwv")


def pile(facts: dict, since: str = "") -> pd.Series:
    """$bn unpaid on each period's last day, as first reported"""
    if TAG not in facts:
        return pd.Series(dtype=float)
    d = pd.DataFrame(facts[TAG]["units"]["USD"]).sort_values("filed"); d = d[d.filed >= since]
    for end, g in d.groupby("end"):
        same = g[g.accn == g.accn.iloc[0]].val
        if same.min() < 0 or same.max() > 1.001 * same.min():
            raise ValueError(f"{end}: {sorted(set(same))} in one filing, so this isn't a pile on one day")
    s = d.drop_duplicates("end").set_index("end").val / 1e9
    s.index = pd.PeriodIndex(pd.to_datetime(s.index), freq="Q")
    return s[~s.index.duplicated()].sort_index()


def spending(facts: dict, co: str) -> pd.Series:
    q = cf.quarterly(facts, CAPEX_TAG.get(co, PPE)) / 1e9
    q.index = pd.PeriodIndex(q.index, freq="Q")
    return q[~q.index.duplicated()].sort_index()


def pairs(u: pd.Series, c: pd.Series, ahead: int = 1) -> pd.DataFrame:
    i = pd.period_range(min(u.index[0], c.index[0]), c.index[-1], freq="Q"); u, c = u.reindex(i), c.reindex(i)
    r = u / c; yoy = np.log(c / c.shift(4))
    return pd.DataFrame(dict(x=r - r.shift(1).rolling(4).mean(), y=yoy.shift(-ahead) - yoy)).dropna()


def shifted(p: pd.DataFrame, gap: int = 4) -> tuple:
    """(Spearman correlation, share of shifts at least as high)"""
    rho = float(spearmanr(p.x, p.y)[0]); x, y, n = p.x.to_numpy(), p.y.to_numpy(), len(p)
    others = [spearmanr(np.roll(x, k), y)[0] for k in range(gap, n - gap + 1)]
    return rho, float((1 + sum(o >= rho - 1e-12 for o in others)) / (1 + len(others)))


def controls(u: pd.Series, c: pd.Series) -> tuple:
    """(correlation with this quarter's growth held fixed, correlation for a pile that never changes)"""
    p = pairs(u, c); g = np.log(c / c.shift(4)).reindex(p.index)
    r = {k: float(spearmanr(a, b)[0]) for k, a, b in (("xy", p.x, p.y), ("xg", p.x, g), ("yg", p.y, g))}
    flat = pairs(pd.Series(1.0, index=u.index), c)
    return (r["xy"] - r["xg"] * r["yg"]) / np.sqrt((1 - r["xg"] ** 2) * (1 - r["yg"] ** 2)), float(spearmanr(flat.x, flat.y)[0])


def cuts(u: pd.Series, c: pd.Series, cut: float = 0.20) -> list:
    y, g = c / c.shift(4) - 1, u / u.shift(4) - 1
    low = y <= -cut + 1e-12; first = [t for t in y.index[low] if not low.get(t - 1, False)]
    return [(t, float(y[t]), [float(g.get(t - k, np.nan)) for k in range(4, -1, -1)]) for t in first]


def main() -> None:
    F = {k: cf.load_facts(os.path.join(DATA, f"{k}_companyfacts.json")) for k in WHO}
    U, C, rows = {k: pile(f, SINCE.get(k, "")) for k, f in F.items()}, {k: spending(f, k) for k, f in F.items()}, []
    for k, n in WHO.items():
        if len(U[k]) and U[k].index[-1] in C[k].index:
            t = U[k].index[-1]; rows.append(dict(part="A", company=n, what=str(t), unpaid=U[k][t], year_before=U[k].get(t - 4, np.nan), spending=C[k][t], weeks=13 * U[k][t] / C[k][t]))
    h = pd.read_csv(os.path.join(os.environ.get("REPORTED_DIR", "reported"), "building_by_hand.csv")); h = h[h.company == "Amazon"].set_index(["item", "period"]).usd_bn
    end, c = h["unpaid_at_year_end", "2025Q4"], spending(cf.load_facts(os.path.join(DATA, "amzn_companyfacts.json")), "amzn")[pd.Period("2026Q3")]
    now = end + h["rise_in_unpaid", "2026H1"] + h["rise_in_unpaid", "2026Q3"]
    rows.append(dict(part="A", company="Amazon", what="2026Q3", unpaid=now, year_before=end - h["rise_in_unpaid", "2025Q4"], spending=c, weeks=13 * now / c))
    for k in TESTED:
        for ahead in (1, 2, 4):
            p = pairs(U[k], C[k], ahead)
            if len(p) >= 12 or (len(p) >= 8 and ahead == 1):
                rho, ch = shifted(p) if len(p) >= 12 else (float(spearmanr(p.x, p.y)[0]), np.nan)
                rows.append(dict(part="B", company=WHO[k], what=f"{ahead} quarters ahead" + (" MAIN" if k == "meta" and ahead == 1 else ""), rho=rho, chance=ch, n=len(p)))
        if len(pairs(U[k], C[k])) >= 8:
            held, flat = controls(U[k], C[k])
            rows += [dict(part="B", company=WHO[k], what=w, rho=x, n=len(pairs(U[k], C[k]))) for w, x in (("added: this quarter's growth held fixed", held), ("added: a pile that never changes", flat))]
        for t, y, g in cuts(U[k], C[k]):
            rows.append(dict(part="C", company=WHO[k], what=f"spending {y:+.0%} in {t}", **{f"q{j - 4}": x for j, x in enumerate(g)}))
    d = pd.DataFrame(rows); d.to_csv("results/unpaid_bills.csv", index=False, float_format="%.3f")
    for part, g in d.groupby("part"):
        print(f"{part}\n{g.dropna(axis=1, how='all').drop(columns='part').round(2).to_string(index=False)}")


if __name__ == "__main__":
    main()
