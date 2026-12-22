"""A026 step 3: the same holdings a year earlier (N-PORT 2025 Q3). python -B audit/holders/a026_year_ago.py"""
import csv,collections,re
f=lambda x: float(x or 0)
L=lambda p: list(csv.DictReader(open(p,encoding='utf-8')))
N,O=L('audit/holders/a026_holdings.csv'),L('audit/holders/a026_holdings_2025q3.csv')
exec([l for l in open('audit/holders/a026_analysis.py').read().split('\nout = []')][0].split('f = lambda x: float(x or 0)\n')[1])
k=lambda r:(r['registrant'],r['series_id'])
for t,R in(('2025q3',O),('2026q3',N)):
    print(t,min(r['report_date'] for r in R),max(r['report_date'] for r in R), collections.Counter(r['UNIT'] for r in R), 'nonUSD check')
    for w in('CoreWeave','Oracle'):
        X=[r for r in R if r['issuer']==w]; par=sum(f(r['BALANCE']) for r in X)/1e9; v=sum(f(r['CURRENCY_VALUE']) for r in X)/1e9
        print(' ',w,len({k(r) for r in X}),'funds face',round(par,2),'val',round(v,2),round(v/par,3))
for w in('CoreWeave','Oracle'):
    a,b=collections.Counter(),collections.Counter(); fa,fb=collections.Counter(),collections.Counter()
    for r in O:
        if r['issuer']==w: a[k(r)]+=f(r['BALANCE'])/1e9; fa[fam(r['registrant'])]+=f(r['BALANCE'])/1e9
    for r in N:
        if r['issuer']==w: b[k(r)]+=f(r['BALANCE'])/1e9; fb[fam(r['registrant'])]+=f(r['BALANCE'])/1e9
    print(w,'new holders',len(set(b)-set(a)),'gone',len(set(a)-set(b)),'up',sum(b[x]>a[x]*1.001 for x in set(a)&set(b)),'down',sum(b[x]<a[x]*.999 for x in set(a)&set(b)))
    for x,_ in sorted(fb.items(),key=lambda t:-t[1])[:7]: print('   ',x,round(fa[x],2),'->',round(fb[x],2))

