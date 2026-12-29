"""
A074 (29 Dec 2026): X072 (src/yardsticks.py): who depends on new money, on three measures. Rebuilt, and one question: next year's spending is set against LAST year's cash flow. Does that matter?

    ~/auditenv2/bin/python -B audit/spacex/a074_yardsticks.py > audit/spacex/a074_output.txt

CONFLICT: Anthropic made this chat; it is a large customer of Amazon, Alphabet and, by press, SpaceX, and a competitor of SpaceX's AI unit.
"""
import csv, sys; sys.path.insert(0, "src")
import closed_window as cw, spacex as sx
P = {r["company"]: {k: (float(v) if k in ("plan", "spent_so_far", "quarters_left", "cash_share", "year_ahead") else v) for k, v in r.items()} for r in csv.DictReader(open("reported/next_quarter_plans.csv"))}
panels = {n: cw.panel(c) for c, n in cw.LABEL.items()}; panels["SpaceX"] = sx.panel(sx.read())
own = {n: cw.fund(p, **cw.CENTRAL)["own_money"] for n, p in panels.items()}; ocf = {n: float(p.ocf.tail(4).sum()) for n, p in panels.items()}; six = [n for n in P if n != "SpaceX"]
short = lambda spend, money: {n: max(0., spend[n] - money[n]) for n in P}
S = {"latest x 4": {n: 4 * float(panels[n].capex.iloc[-1]) for n in P}, "plan's next quarter x 4": {n: 4 * (P[n]["plan"] - P[n]["spent_so_far"]) / P[n]["quarters_left"] * P[n]["cash_share"] for n in P}, "year ahead": {n: P[n]["year_ahead"] for n in P}}
print("1. REBUILT, short by $bn"); print("   " + " " * 26 + "".join(f"{n:>11}" for n in P) + "    the six")
for k, s in S.items(): d = short(s, own); print(f"   {k:26}" + "".join(f"{d[n]:11.0f}" for n in P) + f"{sum(d[n] for n in six):11.0f}")
print("\n2. THE YEAR AHEAD, IF CASH FLOW GROWS TOO (last four quarters, $bn: " + ", ".join(f"{n} {ocf[n]:.0f}" for n in P) + ")")
for g in (.1, .2, .3):
    d = short(S["year ahead"], {n: own[n] + g * ocf[n] for n in P}); print(f"   +{g:.0%}{'':22}" + "".join(f"{d[n]:11.0f}" for n in P) + f"{sum(d[n] for n in six):11.0f}")
d = short(S["year ahead"], {**{n: own[n] + .2 * ocf[n] for n in P}, "SpaceX": own["SpaceX"] + 4 * float(panels["SpaceX"].ocf.iloc[-1]) - ocf["SpaceX"]}); print(f"   +20%, SpaceX at its September pace: SpaceX {d['SpaceX']:.0f}, the six {sum(d[n] for n in six):.0f}")
new = {**S["year ahead"], "Meta": 214., "Microsoft": 233.}; d = short(new, {n: own[n] + .2 * ocf[n] for n in P}); print(f"   +20%, with newer figures for Meta (214) and Microsoft (233): Meta {d['Meta']:.0f}, Microsoft {d['Microsoft']:.0f}, the six {sum(d[n] for n in six):.0f}")
