"""AS044-AS048. Run from repository root. No network."""
from itertools import combinations, islice
import sys, csv, math
import numpy as np

sys.path.insert(0, "src")
import booms as b

out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["test", "case", "value", "unit"])

def emit(test, case, value, unit):
    out.writerow([test, case, round(float(value), 6), unit])

# Clean prices per 100, regular coupons, semiannual 30/360.
def bond(name, t, c, f, p):
    n = math.ceil(t)
    def price(y):
        v = 1/(1+y/2)
        return f*v**t+c/2*(
            sum(v**(t-i) for i in range(n))-(n-t))
    lo, hi = 0, 1
    for _ in range(60):
        mid = (lo+hi)/2
        if price(mid)>p:
            lo=mid
        else:
            hi=mid
    assert abs(price(mid)-p)<1e-7
    emit('spread',name,10000*mid-490,'bp')
    emit('cutoff',name,price(.149),'per 100')

bond('IREN33 Dec22',(7*360+1-22)/180,1,100,40.06)
bond('IREN33 Dec28',(7*360+1-28)/180,1,100,41.46)
bond('IREN31 Dec28',(5*360-150+1-28)/180,0,100,49.35)
bond('NBIS30 Dec28 mark',(4*360-300+15-28)/180,.5,110,68.94)

for n in (3,4):
    rent=sum(51.3*.85*(1/19+(1-i/19)*.0828/4)
             for i in range(n))
    emit('rent',n,rent,'USD bn')
    for ocf in [15.762,4*9.631]:
        gap=150-51.3*.85+rent-(89.855*.75-2.698+ocf)
        emit('gap',str(n)+' payments OCF '+str(ocf),
             gap,'USD bn')

emit('bonds','fall 2025',18+30+17.5+6.5*1.1514+15,'USD bn')

# Reuse selected company rows. Independently enumerate groups.
p=b.company_years('data/booms')
m=b.boom_years(p)
live=m[(m.next>=0)&(m.after>=0)]
rows=[]

for year,x in live.groupby('year'):
    a=np.rint(x[['level','next','after']].to_numpy()
              *1e9).astype('int64')
    n=len(a)
    if n<10:
        continue
    c=combinations(range(n),5)
    num=[0,0]
    while batch:=list(islice(c,20000)):
        v,w,z=a[batch,:].sum(axis=1).T
        for i,k in enumerate([9,8]):
            num[i]+=int(((10*w<=k*v)|(10*z<=k*w)).sum())
    rows.append([year,n,math.comb(n,5),*num])
    for label,val in zip(
        ('filers','groups','cut10','cut20'),rows[-1][1:]):
        emit(label,year,val,'count')

x=np.array(rows)
for i in (3,4):
    emit('weighted',10*(i-2),
         np.average(x[:,i]/x[:,2],weights=x[:,1]),'fraction')
