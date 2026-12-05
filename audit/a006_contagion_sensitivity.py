"""A006: sensitivity of contagion v1's headline (Oracle's profit hit ~1/3 of operating income;
Nvidia second round ~$28B) to two design choices, using src/contagion.py's own functions and
inputs unchanged. Run from a scratch copy of the repo root (DATA_DIR = snapshot 20261202).
  (a) Where the funding shortfall lands. contagion.py puts ALL of it on the four clouds'
      payments (~$110B/yr). Alternatives: pro rata over all planned compute ($856B/5 a year), or
      over all planned costs (compute + other costs, $856B + $262B over 5 years; reported/openai.csv).
  (b) Built vs unbuilt by cloud. contagion.py uses one UNBUILT share for all four clouds.
      Microsoft's ~$40B/yr is a current, filed run-rate (capacity already serving OpenAI), while
      Oracle's $60B/yr starts in 2027 against ~$72B of total current Oracle revenue, so mostly unbuilt.
      Alternative: Microsoft 0% unbuilt, Oracle 75%, AWS/CoreWeave 50% (central)."""
import os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "src"))
import numpy as np, pandas as pd
import contagion as cg, circular_funding as cf

x = cg.exposures(); pay = cg.near_term_payments(x)
oi4 = {}
for co, tk in (("orcl", "Oracle"), ("msft", "Microsoft"), ("amzn", "Amazon"), ("crwv", "CoreWeave")):
    f = cf.load_facts(os.path.join(cg.DATA, f"{co}_companyfacts.json"))
    oi4[tk] = cf.quarterly(f, "OperatingIncomeLoss").tail(4).sum() / 1e9
k_rev = cg.k_per_revenue()
shortfall_2y = 0.5 * 278 / 5 * 2          # repo's anchor: raise half of the plan's average burn, two years
base = {"clouds only (repo)": sum(pay.values()), "pro rata, all compute": 856 / 5,
        "pro rata, all costs": (856 + 262) / 5}
rows = []
for name, pool in base.items():
    phi = shortfall_2y / (pool * 2)
    for uname, ub in (("uniform 50% (repo)", None), ("by cloud: MSFT 0, ORCL 75%", {"Oracle": .75, "Microsoft": 0.0, "Amazon": .5, "CoreWeave": .5})):
        if ub is None:
            d = cg.scenario(phi, pay, oi4, k_rev, cg.FLOW_THROUGH["central"], cg.UNBUILT["central"])
        else:
            parts = [cg.scenario(phi, {c: p}, {c: oi4[c]}, k_rev, cg.FLOW_THROUGH["central"], ub[c]) for c, p in pay.items()]
            d = pd.concat(parts); d.attrs["nvda_revenue_lost"] = cg.NVDA_RATIO * d.capex_cancelled.sum()
        rows.append(dict(shortfall_lands_on=name, phi=round(phi, 3), unbuilt=uname,
                         oracle_hit_pct_oi=round(d.loc["Oracle", "hit_pct_op_income_per_year"] * 100, 1),
                         msft_hit_pct_oi=round(d.loc["Microsoft", "hit_pct_op_income_per_year"] * 100, 1),
                         nvda_second_round_bn=round(d.attrs["nvda_revenue_lost"], 1)))
out = pd.DataFrame(rows)
print(f"cloud payments/yr: " + ", ".join(f"{k} {v:.1f}" for k, v in pay.items()) + f"; k per $ revenue {k_rev:.2f}")
print(out.to_string(index=False))
if len(sys.argv) > 1: out.to_csv(sys.argv[1], index=False)
