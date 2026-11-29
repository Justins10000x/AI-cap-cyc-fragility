"""Data-free tests for src/seller_quality.py."""
import numpy as np
import pandas as pd

import seller_quality as sq


def test_panel_definitions():
    idx = pd.date_range("2025-03-31", periods=8, freq="QE")
    def Fq(vals): return [dict(start=str((d - pd.offsets.QuarterBegin(startingMonth=1)).date()), end=str(d.date()),
                               val=v, filed=str((d + pd.Timedelta(days=30)).date())) for d, v in zip(idx, vals)]
    def Fi(vals): return [dict(end=str(d.date()), val=v, filed=str((d + pd.Timedelta(days=30)).date())) for d, v in zip(idx, vals)]
    U = lambda rows: {"units": {"USD": rows}}
    f = {"CostOfRevenue": U(Fq([25.0] * 8)), "NetIncomeLoss": U(Fq([50.0] * 8)),
         "NetCashProvidedByUsedInOperatingActivities": U(Fq([40.0] * 8)), "GainLossOnInvestments": U(Fq([10.0] * 8)),
         sq.PRETAX: U(Fq([60.0] * 8)), "IncomeTaxExpenseBenefit": U(Fq([12.0] * 8)), "InventoryWriteDown": U(Fq([2.0] * 8)),
         "InventoryNet": U(Fi([30.0] * 8)), "AccountsReceivableNetCurrent": U(Fi([60.0] * 8)), "Assets": U(Fi([500.0] * 8))}
    rev = pd.Series(100.0, index=idx)
    d = sq.panel(rev, f).iloc[-1]
    assert np.isclose(d.inventory_days, 30 / 25 * 91) and np.isclose(d.collection_days, 60 / 100 * 91)
    assert np.isclose(d.cash_conversion, 160 / 200)
    assert np.isclose(d.cash_conversion_ex_gains, 160 / (4 * (50 - 10 * 0.8)))   # tax rate 12/60 = 20%
    assert np.isclose(d.accruals, (200 - 160) / 500) and np.isclose(d.provisions_pct_revenue, 0.02)
