"""A009: could S1, S2 and S4 be computed from Nvidia's 17 Nov 2026 earnings release, before the
S-lights' probabilities were stated (30 Nov 2026)? Uses src/seller_quality.py's own formulas and its
committed history (results/seller_quality_nvda.csv, snapshot 20261202) for the three earlier quarters,
plus the October-2026 quarter typed from the release (primary source, retrieved 2026-12-06):
https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Financial-Results-for-Third-Quarter-Fiscal-2027/
S3 ($390B commitments vs $279B) is from the CFO commentary (8-K Ex. 99.2) as reported by sec-api.io;
not checked against the exhibit itself. Run from a repo root: python audit/a009_s_lights_nowcast.py"""
import pandas as pd
h = pd.read_csv("results/seller_quality_nvda.csv", index_col=0)
q3 = dict(revenue=115_844e6, cost_of_revenue=29_168e6, net_income=65_287e6, ocf=48_253e6,
          inv_gains=1_767e6,          # "gains from equity securities, net" (cash-flow adjustment line)
          pretax=79_017e6, inventory=39_724e6, provisions=680e6)   # provisions: CFO commentary, via sec-api.io
q3["tax"] = q3["pretax"] - q3["net_income"]
d = pd.concat([h[["revenue", "cost_of_revenue", "net_income", "ocf", "inv_gains", "pretax", "tax", "provisions",
                  "inventory", "net_income_ex_gains"]].tail(3), pd.DataFrame([q3], index=["2026-10-25"])])
rate = (d.tax.sum() / d.pretax.sum())
d.loc["2026-10-25", "net_income_ex_gains"] = q3["net_income"] - q3["inv_gains"] * (1 - min(max(rate, 0), .35))
s1 = q3["inventory"] / q3["cost_of_revenue"] * 91
s2 = d.ocf.sum() / d.net_income_ex_gains.sum()
s4 = q3["provisions"] / q3["revenue"]
rows = [("S1 inventory days", s1, "> 150", s1 > 150, 0.10),
        ("S2 cash conversion ex gains (4q)", s2, "< 0.70", s2 < 0.70, 0.20),
        ("S3 commitments cut ($390B vs $279B, secondary)", 390, "< 279", 390 < 279, 0.10),
        ("S4 provisions / revenue", s4, "> 6%", s4 > 0.06, 0.05)]
print("light | value from the 17 Nov release | trips when | tripped | stated on 30 Nov | Brier if scored as a forecast")
for n, v, t, trip, p in rows:
    print(f"{n} | {v:.3f} | {t} | {trip} | {p:.0%} | {(p - trip) ** 2:.4f}")
old = [0.640, 0.423]; new = old + [(p - trip) ** 2 for *_, trip, p in rows]
print(f"\nSCORECARD mean Brier now {sum(old)/2:.3f} (n=2, both nowcasts per A004); "
      f"with S1-S4 scored as forecasts it would be {sum(new)/len(new):.3f} (n={len(new)}): all six would be nowcasts.")
