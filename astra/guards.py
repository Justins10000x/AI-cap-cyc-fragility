"""Independent R006 candidate checks. No file IO, forecasts, or real-data computation."""
from itertools import product
import numpy as np
import pandas as pd

KEY = ['r','margin','d','lag']
DESIGN = set(product(('a10','a12','b_low','b_high'), (.5,.7), ('rental','accounting'), (0,4)))

def complete_revenue(rev, mapping, basis='all'):
    """Missing series leave a missing quarter. Conflicts require source adjudication."""
    if basis not in ('all','filed'):
        raise ValueError('unknown basis')
    m = mapping[(mapping.counts=='yes') & (mapping.series_in_ai_revenue_csv=='yes')]
    if basis=='filed':
        m = m[m.grade.astype(str).str.startswith('filed')]
    if m.empty or m.item.duplicated().any():
        raise ValueError('missing or duplicate mapping')
    rows = rev[rev.item.isin(m.item) & (rev.kind=='actual')].copy()
    rows['period'] = pd.PeriodIndex(rows.period, freq='Q')
    if rows.period.isna().any() or rows.duplicated(['period','item']).any():
        raise ValueError('invalid period or duplicate actual')
    rows['value_usd_bn'] = pd.to_numeric(rows.value_usd_bn, errors='raise')
    table = rows.pivot(index='period', columns='item', values='value_usd_bn').reindex(columns=m.item)
    table = table.replace([np.inf,-np.inf],np.nan).dropna()
    return table.sum(axis=1).sort_index()

def strict_headline(grid):
    """Return a missing median if any required cell is absent, repeated or nonfinite."""
    out = {}
    if grid.quarter.isna().any():
        raise ValueError('missing quarter')
    for q, group in grid.groupby(pd.PeriodIndex(grid.quarter, freq='Q')):
        keys = set(group[KEY].itertuples(index=False, name=None))
        vals = group.A.to_numpy(dtype=float)
        valid = len(group)==len(DESIGN) and keys==DESIGN and np.isfinite(vals).all()
        out[q] = float(np.median(vals)) if valid else np.nan
    return pd.Series(out,dtype=float).sort_index()

def runs(series):
    """Candidate A1 evidence dates only. Missing quarters and ties break runs."""
    if not isinstance(series.index, pd.PeriodIndex) or series.index.has_duplicates or series.index.freqstr!='Q-DEC':
        raise ValueError('need unique calendar quarters')
    x = series.reindex(pd.period_range('2026Q3','2027Q3',freq='Q'))
    changes = x.replace([np.inf,-np.inf],np.nan).diff()
    def hits(mask, n):
        return list(map(str,changes.index[mask.rolling(n).sum()==n]))
    return {'easing':hits(changes>0,2),'stress':hits(changes<0,3)}


def first_print(ledger, quarter, median, snapshot):
    """Return a new in-memory ledger. Caller must persist and timestamp each vintage."""
    q = str(pd.Period(quarter, freq='Q'))
    if q in ledger:
        raise ValueError('first observation already sealed')
    if not snapshot or not np.isfinite(median):
        raise ValueError('need a snapshot and a complete median')
    return {**ledger,q:(float(median),snapshot)}
