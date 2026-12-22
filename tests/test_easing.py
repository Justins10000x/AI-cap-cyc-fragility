"""v1.6 easing lights in src/watchlist.py, on synthetic readings."""
import pandas as pd
import pytest

import watchlist as w


def _r(rows):
    return pd.DataFrame([dict(indicator=i, date=d, value=str(v), unit="", source="test", grade="test")
                         for i, d, v in rows])


def _status(x, code):
    return x.set_index("code").status[code]


def test_easing_and_stress_sides():
    r = _r([("cbre_vacancy_pct", "2026-06-30", 1.4), ("cbre_preleased_pct", "2026-06-30", 80.4),
            ("cloud_azure_rev_usd_bn", "2026-09-30", 33.2), ("cloud_azure_yoy_pct", "2026-09-30", 48),
            ("cloud_gcloud_rev_usd_bn", "2026-09-30", 30.7), ("cloud_gcloud_yoy_pct", "2026-09-30", 103),
            ("cloud_aws_rev_usd_bn", "2026-09-30", 46.0), ("cloud_aws_yoy_pct", "2026-09-30", 39.3),
            ("msft_rpo_ex_openai_yoy_pct", "2026-06-30", 8),
            ("gpu_h100_usd_hr", "2026-08", 4.2), ("gpu_h100_usd_hr", "2026-09", 3.9),
            ("gpu_h100_usd_hr", "2026-10", 3.6), ("gpu_h100_usd_hr", "2026-11", 3.5),   # -16.7% in 3 months
            ("btos_ai_use_pct", "2026-11-15", 17.0), ("btos_ai_use_pct", "2027-11-20", 21.5)])
    ret = pd.DataFrame({"incremental_8q_lag4": [0.40, 0.25]}, index=pd.PeriodIndex(["2026Q2", "2026Q3"], freq="Q"))
    oa = pd.DataFrame([dict(item="revenue", period="2026Q4", value_usd_bn="11.0", kind="actual")])
    x = w.easing(r, ret, oa)
    assert _status(x, "X1") == "easing"
    combined = x.set_index("code").latest["X3"]
    assert combined.startswith("+55.7%")                    # 109.9 / 70.6 - 1
    assert _status(x, "X3") == "easing"
    assert _status(x, "X4") == "STRESS"                      # 8% < 10%
    assert _status(x, "X2") == "STRESS"                      # a T3 trip is X2's stress side
    assert _status(x, "X5") == "waiting for data"
    assert _status(x, "X6") == "STRESS"                      # $11.0B < $12B
    assert _status(x, "X7") == "easing"                      # +4.5 points in a year
    assert _status(x, "X8") == "easing"                      # 25% >= 20%


def test_x7_never_pairs_readings_across_the_wording_change():
    # Census changed the AI questions' wording from the 19 Oct 2026 collection (period ending 1 Nov)
    x = w.easing(_r([("btos_ai_use_pct", "2025-11-30", 17.0), ("btos_ai_use_pct", "2026-12-13", 24.7)]))
    assert _status(x, "X7") == "waiting for data"


def test_in_between_readings_are_neither():
    r = _r([("cbre_vacancy_pct", "2027-06-30", 4.0), ("cbre_preleased_pct", "2027-06-30", 65.0),
            ("btos_ai_use_pct", "2026-12-01", 21.5), ("btos_ai_use_pct", "2027-12-01", 23.5)])
    ret = pd.DataFrame({"incremental_8q_lag4": [0.15]}, index=pd.PeriodIndex(["2027Q2"], freq="Q"))
    x = w.easing(r, ret, None)
    assert _status(x, "X1") == "neither" and _status(x, "X7") == "neither" and _status(x, "X8") == "neither"
    assert _status(x, "X3") == "waiting for data" and _status(x, "X6") == "waiting for data"


def _bdc_facts(assets, navs):
    def pts(vals, unit):
        return {unit: [dict(end=e, val=v, filed=f, form="10-Q") for e, v, f in vals]}
    return {"facts": {"us-gaap": {"Assets": {"units": pts(assets, "USD")},
                                  "NetAssetValuePerShare": {"units": pts(navs, "USD/shares")}}}}


def test_bdc_discount_uses_the_three_largest_and_nav_known_at_each_month_end(tmp_path):
    import json
    sizes = {"ARCC": 30e9, "OBDC": 18e9, "BXSL": 14e9, "FSK": 13e9}
    for t, a in sizes.items():
        json.dump(_bdc_facts([("2026-09-30", a, "2026-11-05")],
                             [("2026-06-30", 20.0, "2026-08-05"), ("2026-09-30", 25.0, "2026-11-05")]),
                  open(tmp_path / f"bdc_{t.lower()}_companyfacts.json", "w"))
        pd.DataFrame({"Date": ["2026-10-30", "2026-11-30"], "Close": [16.0, 20.0]}).to_csv(
            tmp_path / f"{t.lower()}_us_d.csv", index=False)
    names, d = w.bdc_discount(str(tmp_path), "2026-12-08")
    assert names == ["ARCC", "OBDC", "BXSL"]
    assert d.iloc[0] == pytest.approx(16 / 20 - 1)     # October: the September NAV wasn't filed yet
    assert d.iloc[-1] == pytest.approx(20 / 25 - 1)    # November: it was


def test_event_lights_count_only_events_after_registration():
    ev = pd.DataFrame([dict(date="2026-12-07", light="Y1", side="stress", description="before"),
                       dict(date="2027-03-01", light="Y8", side="easing", description="SOFR+250"),
                       dict(date="2027-05-01", light="Y8", side="stress", description="SOFR+650")])
    r = _r([("softbank_cds_5y_bp", "2026-12-05", 501)])
    y = w.structure(r, ev, None).set_index("code").status
    assert y["Y1"] == "no event yet" and y["Y8"] == "STRESS" and y["Y3"] == "neither"
    assert y["Y5"] == "waiting for data"



def test_y5_uses_only_completed_month_ends(tmp_path):
    # a price file ending mid-month must not give a reading dated that month's end
    import json
    for t, a in {"ARCC": 30e9, "OBDC": 18e9, "BXSL": 14e9}.items():
        json.dump(_bdc_facts([("2026-09-30", a, "2026-11-05")], [("2026-09-30", 25.0, "2026-11-05")]),
                  open(tmp_path / f"bdc_{t.lower()}_companyfacts.json", "w"))
        pd.DataFrame({"Date": ["2026-11-30", "2026-12-17"], "Close": [20.0, 15.0]}).to_csv(
            tmp_path / f"{t.lower()}_us_d.csv", index=False)
    names, d = w.bdc_discount(str(tmp_path), "2026-12-08")
    assert list(d.index) == [pd.Timestamp("2026-11-30")] and d.iloc[-1] == pytest.approx(20 / 25 - 1)


def test_y9_reads_oracles_insurance_at_the_registered_lines():
    for bp, want in ((200, "easing"), (201, "neither"), (499, "neither"), (500, "STRESS")):
        r = pd.DataFrame([dict(indicator="orcl_cds_5y_bp", date="2027-01-29", value=bp)])
        assert w.structure(r).set_index("code").status["Y9"] == want


def test_y10_scores_only_deals_priced_after_it_was_registered():
    r = pd.DataFrame([dict(indicator="orcl_cds_5y_bp", date="2027-01-29", value=300)])
    ev = lambda *rows: pd.DataFrame(list(rows), columns=["date", "light", "side", "description"])
    def status(yields, on="2027-03-01", events=None):
        n = pd.DataFrame(dict(date=pd.to_datetime([on] * len(yields)), issuer="x", yield_pct=yields))
        return w.structure(r, events, None, n).set_index("code").status["Y10"]
    assert status([13.0]) == "STRESS" and status([12.99]) == "neither" and status([8.0]) == "neither" and status([7.99]) == "easing"
    assert status([7.0, 13.5]) == "STRESS"
    assert status([13.5], "2026-12-16") == "no event yet"
    assert status([9.0], events=ev(("2027-02-01", "Y10", "stress", "pulled"))) == "STRESS"
    assert status([9.0], events=ev(("2026-12-10", "Y10", "stress", "pulled"))) == "neither"


def test_actual_spending_below_plan_is_not_a_guidance_cut():
    row = lambda v, on, note: dict(company="Amazon", period="CY2026", low_usd_bn=v, high_usd_bn=v, given_on=on, change_vs_prior=note)
    g = pd.DataFrame([row(200, "2026-07-30", "raised"), row(220, "2026-10-29", "raised"), row(190, "2027-02-04", "actual")])
    assert w.guidance_changes(g).change.iloc[0] == pytest.approx(0.10)
