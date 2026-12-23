"""
big4_january.py -- base rates for research's questions on the big four's results of late January and early February 2027 (X057).

Classes a to e were named in experiments/log.csv (commit a709d6e) before the history was collected; "any slows" was added afterwards.

  plans   every first plan given as a number by Meta (from 2019), Alphabet or Amazon (from 2025): its midpoint over the year before's
          spending, against the threshold over 2026's guidance midpoint
  clouds  since 2019, how often the yearly growth rate rose from the quarter before by at least what the threshold needs
  azure   since the September 2022 quarter, growth in constant currency minus the top of Microsoft's own guide
  backlog Microsoft's total backlog in the SEC data, how often lower than the quarter before
  rule    the January rule's pace on the first plans of 2024 to 2026: how often above 1.10 (the fourth-quarter pace only)
  slows   since the December 2022 quarter, how often at least one of the three clouds grew more slowly than the quarter before

    python3 src/big4_january.py     -> results/big4_january_base_rates.csv
"""
from __future__ import annotations
import json
import os

import pandas as pd

from question_base_rates import succession

DATA = os.environ.get("DATA_DIR", "data")
GUIDE_2026 = {"Amazon": 220.0, "Alphabet": 200.0, "Meta": 140.0}                 # midpoints, reported/capex_guidance.csv
PLANS = [("AMZN-Q4-CAPEX27-GE270", "Amazon", 270), ("AMZN-Q4-CAPEX27-GE300", "Amazon", 300), ("GOOGL-Q4-CAPEX27-GE300", "Alphabet", 300),
         ("GOOGL-Q4-CAPEX27-GE350", "Alphabet", 350), ("META-Q4-CAPEX27-GE180", "Meta", 180), ("META-Q4-CAPEX27-GE200", "Meta", 200)]


def yearly_growth(revenue: pd.Series) -> pd.Series:
    """Growth on the same quarter a year earlier, in per cent, to one decimal as the questions are."""
    return ((revenue / revenue.shift(4) - 1) * 100).round(1).dropna()


def backlog() -> pd.Series:
    d = json.load(open(os.path.join(DATA, "msft_companyfacts.json")))["facts"]["us-gaap"]["RevenueRemainingPerformanceObligation"]["units"]["USD"]
    s = {}
    for o in d:
        s.setdefault(o["end"], o["val"] / 1e9)               # as first filed
    return pd.Series(s).sort_index()


def rates(plans: pd.DataFrame, cloud: pd.DataFrame, rpo: pd.Series, first: pd.DataFrame) -> pd.DataFrame:
    grew = (plans.plan_low + plans.plan_high) / 2 / plans.spent_year_before
    rows = [(q, x / GUIDE_2026[co], grew >= x / GUIDE_2026[co]) for q, co, x in PLANS]
    aws, gcp = yearly_growth(cloud.aws_usd_mn), yearly_growth(cloud.google_cloud_usd_mn)
    for q, s, x in (("AMZN-Q4-AWS-GE40", aws, 40.0), ("GOOGL-Q4-GCLOUD-GE110", gcp, 110.0)):
        need = round(x - s.iloc[-1], 1)
        step = s.diff().round(1).dropna()
        rows.append((q, need, step[step.index >= "2019Q1"] >= need))
    done = cloud.dropna(subset=["azure_cc_pct", "azure_guide_top_pct"])
    need = 52 - cloud.azure_guide_top_pct["2026Q4"]
    rows.append(("MSFT-Q2FY27-AZURE-GE52", need, done.azure_cc_pct - done.azure_guide_top_pct >= need))
    rows.append(("MSFT-Q2FY27-RPO-DOWN", 0, rpo.diff().dropna() < 0))
    rows.append(("BIG4-PLANS27-RISING", 1.10, first.first_plan_usd_bn / 4 / first.fourth_quarter_usd_bn > 1.10))
    three = pd.DataFrame(dict(a=aws, g=gcp, z=cloud.azure_cc_pct)).dropna().diff().round(1).dropna()
    rows.append(("CLOUDS-ANY-SLOWS-2026Q4", 0, (three < 0).any(axis=1)))
    return pd.DataFrame([dict(zip(("qid", "needs", "k", "n", "base_rate"), (q, need, *succession(h)))) for q, need, h in rows])


def main() -> None:
    r = rates(pd.read_csv("reported/january_first_plans.csv"), pd.read_csv("reported/cloud_growth_history.csv", comment="#", index_col=0),
              backlog(), pd.read_csv("reported/capex_first_plans.csv"))
    r.to_csv("results/big4_january_base_rates.csv", index=False, float_format="%.3f")
    print(r.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
