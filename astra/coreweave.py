"""AS002. USD billions, annual cash envelope, no default or price forecast.
Run python3 -B astra/coreweave.py [project root]. No files written.
"""
import json, csv, hashlib, math, sys
from pathlib import Path
from dataclasses import dataclass, replace

SNAP = '20261218'
END = '2026-09-30'
SHA = '02f2e4d850c0d4ca4cf30791d4abbde58dd3459e9eb38bbd7799baa1a840327e'

@dataclass(frozen=True)
class Inputs:
    cash: float
    restricted: float
    debt_due: float
    lease: float
    ocf: float
    advance: float
    capex: float
    sales: float
    ar: float

def extract(root):
    raw = (root/'data/crwv_companyfacts.json').read_bytes()
    manifest = json.loads((root/f'data_manifests/{SNAP}.json').read_text())
    if hashlib.sha256(raw).hexdigest() != SHA or manifest['files']['crwv_companyfacts.json']['sha256'] != SHA:
        raise ValueError('Restore snapshot 20261218 in a separate directory')
    tags = json.loads(raw)['facts']['us-gaap']
    def fact(tag, end=END, start=None):
        rows = [r for r in tags[tag]['units']['USD'] if r['end']==end and r.get('start')==start
                and r['form'] in ('10-Q','10-K') and r['filed']<='2026-12-18']
        first = min(r['filed'] for r in rows)
        vals = {r['val'] for r in rows if r['filed']==first}
        if len(vals)!=1:
            raise ValueError('conflicting '+tag)
        return vals.pop()/1e9
    def trailing(tag):
        return fact(tag,'2025-12-31','2025-01-01')-fact(tag,'2025-09-30','2025-01-01')+fact(tag,END,'2026-01-01')
    x = Inputs(fact('CashAndCashEquivalentsAtCarryingValue'),
               fact('RestrictedCashAndCashEquivalentsAtCarryingValue')+fact('RestrictedCashAndCashEquivalentsNoncurrent'),
               fact('LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths'),
               fact('FinanceLeaseLiabilityCurrent'),
               trailing('NetCashProvidedByUsedInOperatingActivities'),
               trailing('IncreaseDecreaseInContractWithCustomerLiability'),
               trailing('PaymentsToAcquirePropertyPlantAndEquipment'),
               trailing('RevenueFromContractWithCustomerExcludingAssessedTax'),
               fact('AccountsReceivableNetCurrent'))
    total = fact('CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents')
    if abs(x.cash+x.restricted-total)>1e-6:
        raise ValueError('cash reconciliation')
    with (root/'results/census_minsky.csv').open() as f:
        row, = [r for r in csv.DictReader(f) if r['node']=='crwv' and r['quarter_end']==END]
    for key,value in [('ocf_4q',x.ocf),('ocf_ex_deferred_revenue_4q',x.ocf-x.advance),
                      ('principal_due',x.debt_due),('finance_lease_current',x.lease)]:
        if abs(float(row[key])/1e9-value)>1e-6:
            raise ValueError('census mismatch '+key)
    with (root/'results/circular_crwv.csv').open() as f:
        quarters = [r for r in csv.DictReader(f) if '2025-12-31'<=r['']<=END]
    if len(quarters)!=4 or len({r[''] for r in quarters})!=4:
        raise ValueError('quarter coverage')
    for key,value in [('ocf_q',x.ocf),('revenue_q',x.sales),('capex_q',x.capex)]:
        if abs(sum(float(r[key]) for r in quarters)/1e9-value)>1e-6:
            raise ValueError('quarterly mismatch '+key)
    return x

@dataclass(frozen=True)
class Case:
    spend: float = .25        # fraction of trailing capex
    repeat: float = .5        # fraction of trailing net contract liability growth
    roll: float = 1.          # maximum fraction of debt due refinanced
    spread: float = 0.        # incremental annual rate on renewed balance
    years: float = .5         # average time new rates apply
    haircut: float = 0.       # collateral value loss
    secured: float = .5       # illustrative share of due debt subject to collateral test
    ltv: float = .6           # existing loan/value
    limit: float = .75        # permitted new loan/value
    collection: float = 1.    # fraction of starting AR collected vs full collection
    utilisation: float = 1.   # relative to reference activity, not absolute occupancy
    variable: float = .5      # fraction of sales responsive to usage
    contribution: float = .6  # marginal cash contribution on that revenue
    reserve: float = 0.       # minimum closing cash
    fresh: float = 0.         # incremental non-roll cash net of associated costs

def capacity(s):
    return 1-s.secured+s.secured*min(1.,s.limit*(1-s.haircut)/s.ltv)

def cash(x,s):
    for k,v in vars(s).items():
        if not math.isfinite(v) or v<0 or (k not in ('fresh','reserve','spend','repeat','spread') and v>1):
            raise ValueError(k)
    if not s.ltv or not s.limit:
        raise ValueError('LTV')
    renewal = x.debt_due*min(s.roll,capacity(s))
    return (x.cash+x.ocf-x.advance*(1-s.repeat)+s.fresh-s.reserve
            -x.capex*s.spend-x.lease-x.debt_due+renewal*(1-s.spread*s.years)
            -x.ar*(1-s.collection)-x.sales*s.variable*s.contribution*(1-s.utilisation))

def boundary(x,s,key):
    """Tight feasible bound on [0,1]. None means no feasible point in that interval."""
    rising = key in ('repeat','roll','collection','utilisation')
    if key not in ('repeat','roll','collection','utilisation','haircut','spread','spend'):
        raise ValueError(key)
    good,bad = (1.,0.) if rising else (0.,1.)
    def f(v):
        return cash(x,replace(s,**{key:v}))
    if f(good)<-1e-10:
        return None
    if f(bad)>=0:
        return bad
    for _ in range(55):
        mid = (good+bad)/2
        if f(mid)>=0:
            good=mid
        else:
            bad=mid
    return good

def report(x):
    print(SNAP,END,SHA)
    print(x)
    print('OCF excluding advance growth',round(x.ocf-x.advance,6))
    print('repeat  capex  full-roll headroom ($bn)  minimum rollover')
    for a in [0,.5,1]:
        print('max spend share at full rollover',boundary(x,Case(repeat=a),'spend'))
        for k in [0,.25,.5,1]:
            s=Case(repeat=a,spend=k)
            r=boundary(x,s,'roll')
            print(f'{a:5.0%} {k:6.0%} {cash(x,s):10.4f}', 'infeasible' if r is None else f'{r:10.2%}')
    for name,s in [('illustration',Case()),('joint',Case(spread=.04,haircut=.25,collection=.9,utilisation=.9))]:
        print(name,'cash',round(cash(x,s),5),'roll ceiling',capacity(s))
        for k in ('repeat','roll','spend','spread','haircut','collection','utilisation'):
            b=boundary(x,s,k)
            print(k,'infeasible' if b is None else f'{b:.3%}')
    print('full spend, full repeat, no roll',cash(x,Case(spend=1,repeat=1,roll=0)))
    for field,metric in [('secured','haircut'),('variable','utilisation')]:
        for share in (0,.5,1):
            print(field, share, metric, boundary(x,replace(Case(),**{field:share}),metric))
    print('joint bridge')
    s=Case()
    for k,v in [('spread',.04),('haircut',.25),('collection',.9),('utilisation',.9)]:
        s=replace(s,**{k:v})
        print(k,round(cash(x,s),6))

if __name__=='__main__':
    report(extract(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]))
