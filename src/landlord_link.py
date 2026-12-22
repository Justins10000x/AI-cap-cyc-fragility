"""
landlord_link.py -- what a credit event at CoreWeave or Oracle does to the lenders of the companies that rent sites to them.
Contagion v2 has no such link. Two steps, agreed with the audit (its session 25) and fixed before the first run (X048):

  1. THE CUT. Oracle goes to junk at two agencies but pays its rent. No cash is lost. Its landlords' debt is marked down, because
     that debt is only as good as the lease: MARK, 10 / 15 / 25% of face. Anchor: HSBC sold a slice of a loan on an Oracle site
     near 85 cents after Oracle's force majeure notice, and slices of another went above 90.
  2. A MISSED RENT. The tenant defaults. The landlord's lenders lose what re-letting or selling the site doesn't recover:
     RECOVERY 80 / 60 / 40% of face. A judgement: the building stays, but few tenants can use it.
  The tenant's own debt loses 60% in a default (contagion v2's central case) and is not marked for a cut.

Scenario arithmetic, not a forecast. The landlords' total is a floor: only issues with a published size count. The landlords are not
nodes, so this changes no odds of a second event. It shows how much more lenders lose than the tenant's own debt suggests.

Corrected 23 Dec after the audit's check (A031), with the rates unchanged: ComputeCo 2 rents to Oracle, and each event is shown on all
the debt committed and on the part drawn by mid-2026 (drawn_share), since money not yet lent can't be lost. Where no drawn share is
known, all of it counts as drawn.

    python3 src/landlord_link.py      -> results/landlord_link.csv
"""
from __future__ import annotations
import pandas as pd

import landlord_debt as ld

MARK = {"low": 0.10, "central": 0.15, "high": 0.25}
RECOVERY = {"low": 0.80, "central": 0.60, "high": 0.40}         # low loss to high loss
OWN_DEBT, OWN_LOSS = {"Oracle": 134.851, "CoreWeave": 47.505}, 0.60
EVENTS = [("CoreWeave", "default"), ("Oracle", "cut to junk"), ("Oracle", "default")]


def losses(t: pd.DataFrame, funds_mn: dict | None = None) -> pd.DataFrame:
    """One row per event and case. funds_mn: issuer -> $M seen in US funds, for the share of the landlords' debt that is visible."""
    rows = []
    for tenant, event in EVENTS:
        x = t[(t.tenant == tenant) & t.issue_usd_bn.notna()]
        face = float(x.issue_usd_bn.sum())
        drawn = float((x.issue_usd_bn * x.drawn_share.fillna(1.0)).sum()) if "drawn_share" in x else face
        seen = sum((funds_mn or {}).get(i, 0.0) for i in x.issuer) / 1000
        for case in ("low", "central", "high"):
            rate = MARK[case] if event == "cut to junk" else 1 - RECOVERY[case]
            own = OWN_DEBT[tenant] * OWN_LOSS if event == "default" else 0.0
            rows.append(dict(tenant=tenant, event=event, case=case, landlords_debt=face, landlords_seen_in_funds=seen, landlord_loss=face * rate, drawn_mid_2026=drawn, landlord_loss_drawn=drawn * rate,
                             kind="mark-down" if event == "cut to junk" else "loss", own_debt_loss=own, total=face * rate + own))
    return pd.DataFrame(rows)


def main() -> None:
    t = ld.issues()
    d = pd.read_csv("results/landlord_debt.csv")
    seen = d[(d.quarter == "2026q3")].set_index("issuer").value_mn.to_dict()
    out = losses(t, seen)
    out.to_csv("results/landlord_link.csv", index=False, float_format="%.2f")
    print(out.round(1).to_string(index=False))
    unsized = t[t.tenant.isin(OWN_DEBT) & t.issue_usd_bn.isna()].issuer.tolist()
    print(f"left out, size unknown: {', '.join(unsized) or 'none'}")


if __name__ == "__main__":
    main()
