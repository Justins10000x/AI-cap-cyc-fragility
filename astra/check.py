"""Run from repo root with python -B astra/check.py. Synthetic data only."""
from pathlib import Path
import sys, unittest
from unittest.mock import patch
import numpy as np
import pandas as pd
from guards import complete_revenue, strict_headline, runs, first_print
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import revenue_adequacy as ra

M = pd.DataFrame([('a','yes','yes','filed_demo'),('b','yes','yes','reported')],
                 columns=['item','counts','series_in_ai_revenue_csv','grade'])
R = pd.DataFrame([('a','2026Q3',2.,'actual'),('b','2026Q3',3.,'actual')],
                 columns=['item','period','value_usd_bn','kind'])
Q = pd.Period('2026Q3','Q')
def fixture():
    c = pd.DataFrame({'dK':[100e9,120e9],'cip':[0.,20e9],'serv_share':[.5,.5]},index=[Q-4,Q])
    return {'msft':c},pd.Series({Q:5.}),.2,{'msft':5.}

def sample():
    return ra.compute(*fixture(),allow=True)  # synthetic fixture only

class Controls(unittest.TestCase):
    def test_lock(self):
        self.assertIsNone(ra.REGISTERED)
        with patch.object(ra, "registered", return_value=False, create=True), self.assertRaises(RuntimeError):
            ra.compute(*fixture())
    def test_arithmetic(self):
        g = sample()
        self.assertEqual(len(g),32)
        for row in g.itertuples():
            rate = .10 if row.r in ('a10','b_low') else .12
            charge = (100 if row.lag else 120)*rate + 50*.20 + 50*.05
            self.assertAlmostEqual(row.A,20*row.margin/charge)
        self.assertAlmostEqual(strict_headline(g)[Q],ra.headline(g)['median'].iloc[0])
    def test_full(self):
        for basis,expected in [('all',5.),('filed',2.)]:
            self.assertEqual(complete_revenue(R,M,basis)[Q],expected)
            self.assertEqual(ra.revenue(R,M,basis)[Q],expected)
    def test_missing_series(self):
        self.assertTrue(complete_revenue(R.iloc[:1],M).empty)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            complete_revenue(pd.concat([R,R.iloc[:1].assign(value_usd_bn=9.)]),M)
    def test_bad_grid(self):
        g = sample()
        for broken in [g.iloc[1:],pd.concat([g.iloc[1:],g.iloc[1:2]]),g.assign(A=np.inf),
                       g.assign(A=g.A.where(g.lag==0))]:
            self.assertTrue(np.isnan(strict_headline(broken)[Q]))
    def test_calendar(self):
        def evidence(values):
            return runs(pd.Series(values,index=pd.period_range(Q,periods=len(values),freq='Q')).dropna())
        self.assertEqual(evidence([1,2,None,3,4]),{'easing':[],'stress':[]})
        self.assertEqual(evidence([4,3,2,1,1])['stress'],['2027Q2'])
        self.assertEqual(evidence([1,2,2,3,4])['easing'],['2027Q3'])
        self.assertEqual(evidence([1,1,1,1,2,3])['easing'],[])
    def test_vintage(self):
        h = pd.DataFrame([('demo','2024-07',4.),('demo','2026-09',4.),('demo','2027-07',2.)],
                         columns=['series','date','usd_per_gpu_hr'])
        initial = ra.rental_d(h.iloc[:2])[0]
        revised = ra.rental_d(h)[0]
        self.assertNotEqual(initial,revised)
        quarters = pd.period_range(Q, periods=3, freq='Q')
        stock = pd.DataFrame({'dK':[100e9]*3,'cip':[0.]*3,'serv_share':[.1,.5,.9]},index=quarters)
        lagged = stock.copy()
        lagged.index = quarters-4
        caps = {'msft':pd.concat([lagged,stock])}
        sales = pd.Series([5.,6.,7.2],index=quarters)
        dates = []
        ledger = {}
        for decline in (initial,revised):
            series = strict_headline(ra.compute(caps,sales,decline,{'msft':5.},allow=True))
            print('Synthetic rental rate, prior medians, evidence:',round(decline,4),
                  series.round(4).tolist(),runs(series),flush=True)
            if not ledger:
                for q, value in series.items():
                    ledger = first_print(ledger,q,value,'demo-initial')
            else:
                for q, value in series.items():
                    with self.assertRaises(ValueError):
                        first_print(ledger,q,value,'demo-revised')
            dates.append(runs(series)['easing'])
        self.assertEqual(dates,[['2027Q1'],[]])

def probes():
    print('Synthetic observations on imported implementation',flush=True)
    print('Missing b, revenue returned:',ra.revenue(R.iloc[:1],M).tolist())
    dup = pd.concat([R,R.iloc[:1].assign(value_usd_bn=9.)])
    for x in (dup, dup.iloc[::-1]):
        with unittest.TestCase().assertRaisesRegex(ValueError, "two values"):
            ra.revenue(x, M)
    print("Conflicting duplicates rejected in both orders")
    g = sample()
    print('Complete and missing lag group:',ra.headline(g).to_dict('records'),
          ra.headline(g.assign(A=g.A.where(g.lag==0))).to_dict('records'),flush=True)

if __name__=='__main__':
    probes()
    unittest.main(verbosity=2)
