import pandas as pd
import pytest

import big4_january as b


def test_yearly_growth_compares_the_same_quarter():
    s = pd.Series([100, 100, 100, 100, 110, 150], index=[f"2025Q{i}" for i in range(1, 5)] + ["2026Q1", "2026Q2"])
    assert b.yearly_growth(s).round(1).tolist() == [10.0, 50.0]


def test_rates_count_what_the_threshold_needs():
    plans = pd.DataFrame(dict(company=["A", "B"], plan_low=[120, 140], plan_high=[130, 160], spent_year_before=[100, 100]))     # +25%, +50%
    q = [f"{y}Q{i}" for y in range(2018, 2027) for i in range(1, 5)][:-1]
    cloud = pd.DataFrame(dict(aws_usd_mn=[1000 * 1.05 ** i for i in range(len(q))], google_cloud_usd_mn=[500 * 1.06 ** i for i in range(len(q))],
                              azure_cc_pct=[float("nan")] * (len(q) - 3) + [40, 45, 44], azure_guide_top_pct=[float("nan")] * (len(q) - 3) + [40, 42, 42]), index=q)
    cloud.loc["2026Q4"] = [float("nan")] * 3 + [50]
    cloud.loc[["2026Q4"], ["aws_usd_mn", "google_cloud_usd_mn"]] = float("nan")
    r = b.rates(plans, cloud, pd.Series([5.0, 4, 6]),
                pd.DataFrame(dict(first_plan_usd_bn=[100, 200], fourth_quarter_usd_bn=[25, 25]))).set_index("qid")
    assert r.k["AMZN-Q4-CAPEX27-GE270"] == 2 and r.k["AMZN-Q4-CAPEX27-GE300"] == 1 and r.k["GOOGL-Q4-CAPEX27-GE350"] == 0
    assert (r.k["MSFT-Q2FY27-AZURE-GE52"], r.n["MSFT-Q2FY27-AZURE-GE52"]) == (2, 3)
    assert (r.k["MSFT-Q2FY27-RPO-DOWN"], r.n["MSFT-Q2FY27-RPO-DOWN"]) == (1, 2)
    assert r.k["BIG4-PLANS27-RISING"] == 1 and r.k["CLOUDS-ANY-SLOWS-2026Q4"] == 1


def test_google_cloud_quarters_add_up_to_the_filed_years():
    c = pd.read_csv("reported/cloud_growth_history.csv", comment="#", index_col=0).google_cloud_usd_mn
    for y, total in ((2020, 13059), (2023, 33088), (2024, 43229), (2025, 58705)):
        assert c[[f"{y}Q{i}" for i in range(1, 5)]].sum() == pytest.approx(total, abs=5)
