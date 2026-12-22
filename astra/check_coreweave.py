"""Synthetic regression tests. No project data or live feeds required."""
import unittest
from dataclasses import replace
from coreweave import Case, Inputs, cash, capacity, boundary

X=Inputs(cash=4,restricted=2,debt_due=10,lease=.5,ocf=7,advance=6,capex=26,sales=10,ar=4)

class Tests(unittest.TestCase):
    def test_direct_cash(self):
        # 4 + (7 - 3) - 6.5 - .5, full principal replaced
        self.assertAlmostEqual(cash(X,Case()),1)
        self.assertAlmostEqual(cash(X,Case(roll=0)),-9)
        self.assertAlmostEqual(cash(X,Case(reserve=1)),0)
        self.assertAlmostEqual(cash(replace(X,restricted=88),Case()),1)
    def test_repetition(self):
        self.assertAlmostEqual(cash(X,Case(repeat=0)),-2)
        self.assertAlmostEqual(cash(X,Case(repeat=1)),4)
    def test_joint(self):
        s=Case(spread=.04,haircut=.36,collection=.9,utilisation=.9)
        # 0.64*0.75/0.60 = 0.8 secured capacity, 0.9 overall
        self.assertAlmostEqual(capacity(s),.9)
        self.assertAlmostEqual(cash(X,s),1-1-.18-.4-.3)
        self.assertAlmostEqual(cash(X,replace(s,roll=.8)),1-2-.16-.4-.3)
    def test_solutions(self):
        expected=dict(spend=7.5/26,roll=.9,collection=.75,utilisation=2/3,
                      spread=.2,haircut=.36,repeat=1/3)
        for k,v in expected.items():
            with self.subTest(k=k):
                self.assertAlmostEqual(boundary(X,Case(),k),v)
                self.assertAlmostEqual(cash(X,replace(Case(),**{k:v})),0)
    def test_edges(self):
        self.assertIsNone(boundary(X,Case(spend=1),'roll'))
        self.assertEqual(boundary(X,Case(fresh=30),'roll'),0)
        self.assertEqual(boundary(X,Case(secured=0),'haircut'),1)
        self.assertEqual(boundary(X,Case(variable=0),'utilisation'),0)
        self.assertAlmostEqual(boundary(X,Case(reserve=1),'roll'),1)
        self.assertAlmostEqual(boundary(X,Case(reserve=1),'haircut'),.2)
    def test_validation(self):
        for s in [Case(roll=1.1),Case(ltv=0),Case(spread=-1),Case(repeat=float('nan'))]:
            with self.assertRaises(ValueError):
                cash(X,s)
    def test_monotone(self):
        for k in ['roll','collection','utilisation','repeat','haircut','spend','spread']:
            vals=[cash(X,replace(Case(spread=.04,haircut=.3),**{k:i/100})) for i in range(101)]
            self.assertEqual(vals,sorted(vals,reverse=k in ('haircut','spend','spread')))

if __name__=='__main__':
    unittest.main(verbosity=2)
