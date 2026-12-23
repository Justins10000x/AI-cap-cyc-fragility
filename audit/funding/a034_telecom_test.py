"""
a034_telecom_test.py -- a clean test of the renewed-debt version of X053 on telecoms T1 had not found, and a check of X052's lease rents.

telecom2000_inputs.csv was written and hashed (telecom2000_inputs_written.txt) before this script existed; Global Crossing (telecom2000_inputs_2.csv) was
found later and hashed before the re-run. T1's formula and ranking are imported, not copied.
The simple ratio, operating cash flow / spending, was added by the audit after seeing the figures, so it is a description, not a test.

    python3 audit/funding/a034_telecom_test.py
"""
from itertools import combinations, product
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from telecom2000 import cover, rank  # noqa: E402

K = ["ocf", "capex", "liquid", "due", "dividends"]


def score(t: pd.DataFrame) -> pd.DataFrame:
    t = t.dropna(subset=["ocf"]).copy()
    t["registered"] = [cover(*r) for r in t[K].itertuples(index=False)]
    t["renewed"] = [cover(*r, rolled=1.0) for r in t[K].itertuples(index=False)]
    t["simple"] = t.ocf / t.capex
    return t


def inputs() -> pd.DataFrame:
    a, b = (pd.read_csv(ROOT / f"audit/funding/telecom2000_inputs{x}.csv") for x in ("", "_2"))
    return pd.concat([a[~a.company.isin(b.company)], b], ignore_index=True)


def by_luck(t: pd.DataFrame, col: str) -> float:
    """share of all ways to deal out the 'failed' labels that score at least as well"""
    got, n, hits, total = rank(t, col)[0], int((t.failed == "yes").sum()), 0, 0
    for c in combinations(range(len(t)), n):
        lab = ["yes" if i in c else "no" for i in range(len(t))]
        hits += rank(t.assign(failed=lab), col)[0] >= got - 1e-9
        total += 1
    return hits / total


def main() -> None:
    new = score(inputs())
    old = score(pd.read_csv(ROOT / "reported/telecom_2000.csv"))
    both = pd.concat([old, new])
    print("1. The seven new companies\n" + new[["company", "failed", "registered", "renewed", "simple"]].sort_values("renewed").round(3).to_string(index=False))
    for name, t in (("seven new", new), ("T1's seven", old), ("all fourteen", both)):
        for c in ("registered", "renewed", "simple"):
            s, n = rank(t, c)
            print(f"   {name:13s} {c:11s} failed lower in {s:g} of {n} pairs ({s / n:.0%}); this good by luck {by_luck(t, c):.1%}")
    print("\n2. What it leans on (renewed version, seven new companies)")
    alt = {
        "Exodus's non-current shares counted as cash": ("Exodus", dict(liquid=805.0 + 413.5)),
        "Global Crossing as restated": ("Global Crossing", dict(ocf=734, capex=4112)),
        "Global Crossing with restricted cash": ("Global Crossing", dict(liquid=1623)),
        "Williams's short-term investments at zero": ("Williams Communications", dict(liquid=213.9)),
        "AT&T's dividend 2,000": ("AT&T", dict(dividends=2000)), "AT&T's dividend 4,000": ("AT&T", dict(dividends=4000)),
        "Verizon's dividend 4,000": ("Verizon", dict(dividends=4000)), "Verizon's dividend 5,000": ("Verizon", dict(dividends=5000)),
    }
    raw = inputs()
    for what, (co, ch) in alt.items():
        r = raw.copy()
        for k, v in ch.items():
            r[k] = r[k].astype(float)
            r.loc[r.company == co, k] = v
        x = score(r)
        s, n = rank(x, "renewed")
        print(f"   {what:46s} {co} {x[x.company == co].renewed.iloc[0]:.2f} -> {s:g} of {n}")
    q = score(raw[raw.company != "Qwest"])
    print("   without Qwest (restated, and an exchange)      ", "%g of %d" % rank(q, "renewed"))
    print("\n3. Old phone monopolies or new builders? (all fourteen)")
    bells = {"SBC", "BellSouth", "Verizon", "AT&T", "Sprint", "Qwest"}
    for lab, m in (("old networks", both.company.isin(bells)), ("new builders", ~both.company.isin(bells))):
        x = both[m]
        print(f"   {lab}: {(x.failed == 'yes').sum()} of {len(x)} failed;", ", ".join(f"{c}: {rank(x, c)[0]:g} of {rank(x, c)[1]}" for c in ("renewed", "simple")))
    w = pd.read_csv(ROOT / "results/window_forward.csv").query("growth_case == 'none'").set_index("company")
    print("\n4. The simple ratio today: last four quarters, and against the latest quarter x 4")
    for c, r in w.iterrows():
        print(f"   {c:10s} {r.ocf_last_year / r.spent_last_year:.2f}  {r.ocf_last_year / r.latest_x4:.2f}")
    print("\n5. X052's lease rents ($B)")
    h = pd.read_csv(ROOT / "reported/hidden_obligations.csv").query("item == 'leases_not_commenced'")
    full = h.usd_bn / h.terms_years
    def paid(a, b, wait):  # leases start evenly over 0..2*wait years; rent paid between years a and b
        n = 2000
        return full * sum(((a + (b - a) * (i + .5) / n) / (2 * wait)).clip(upper=1) for i in range(n)) / n * (b - a)
    w8 = h.start_years
    lag = h.node.map(lambda n: 1 / 12 if n == "orcl" else 0.25)  # years from each balance sheet to the end of 2026
    print(f"   all started: {full.sum():.1f} a year (T1: 85)")
    print(f"   first twelve months from the balance sheets: {paid(0 * lag, 1 + 0 * lag, w8).sum():.1f} (T1: 11)")
    print(f"   calendar 2027: {paid(lag, 1 + lag, w8).sum():.1f};  2028: {paid(1 + lag, 2 + lag, w8).sum():.1f};  2029: {paid(2 + lag, 3 + lag, w8).sum():.1f}")
    print(f"   calendar 2027 if starts come twice as fast: {paid(lag, 1 + lag, w8 / 2).sum():.1f}")


if __name__ == "__main__":
    main()
