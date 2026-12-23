"""
telecom2000.py -- would the closed-window test have picked out the telecom companies that failed after 2000? (experiments/log.csv X053)

The list, the outcome (bankruptcy or distressed exchange by the end of 2003) and the measure were fixed before any figure was read:
own money over spending on fiscal 2000 figures, as in closed_window.py's central case, with spending = the year's total.
  rank     share of (failed, survived) pairs in which the failed company had the lower cover. 0.5 is chance
A second version, with maturing debt rolled over, was added after seeing the first on research's seven. The audit then found seven more,
wrote them down and hashed them before scoring (A034): that is the second version's clean test. Missing companies are counted, not replaced.

    python3 src/telecom2000.py      -> results/telecom_2000.csv
"""
from __future__ import annotations
import pandas as pd


def cover(ocf, capex, liquid, due, dividends, rolled: float = 0.0, kept: float = 0.25) -> float:
    return max(0.0, ocf + liquid * (1 - kept) - due * (1 - rolled) - dividends) / capex


def rank(t: pd.DataFrame, col: str) -> tuple:
    f, s = t[t.failed == "yes"][col], t[t.failed == "no"][col]
    score = sum(1.0 if a < b else 0.5 if a == b else 0.0 for a in f for b in s)
    return score, len(f) * len(s)


def main() -> None:
    t = pd.read_csv("reported/telecom_2000.csv")
    have = t.dropna(subset=["ocf"]).copy()
    k = ["ocf", "capex", "liquid", "due", "dividends"]
    have["covered"] = [cover(*r) for r in have[k].itertuples(index=False)]
    have["covered_if_rolled"] = [cover(*r, rolled=1.0) for r in have[k].itertuples(index=False)]
    have = have.sort_values("covered")
    have[["company", "failed", "found_by", "covered", "covered_if_rolled", "outcome"]].to_csv("results/telecom_2000.csv", index=False, float_format="%.3f")
    print(have[["company", "failed", "covered", "covered_if_rolled"]].round(2).to_string(index=False))
    for c in ("covered", "covered_if_rolled"):
        for who, x in (("research's seven", have[have.found_by == "research"]), ("audit's seven", have[have.found_by == "audit"]), ("all", have)):
            s, n = rank(x, c)
            print(f"{c}, {who}: failed lower in {s:g} of {n} pairs ({s / n:.0%})")
    for lo, hi in ((0, .5), (.5, 1), (1, 99)):
        x = have[(have.covered >= lo) & (have.covered < hi)]
        print(f"  covered {lo} to {hi}: {(x.failed == 'yes').sum()} of {len(x)} failed")
    print(f"missing: {', '.join(t[t.ocf.isna()].company)}")
    print(f"WorldCom on its restated figures, debt rolled: {cover(4227, 11484, 382, 7200, 0, 1.0):.2f}")


if __name__ == "__main__":
    main()
