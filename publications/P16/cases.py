"""Prepare inputs for other16.cpp. Run in the directory with K.csv."""
import csv, numpy as np
from math import gcd
def limit(d,k):
    goal=d**(2*k-2)
    l=0; h=d**3+1
    while h-l>1:
        x=(h+l)//2
        if x**(k-2)<=goal: l=x
        else: h=x
    assert l**(k-2)<=goal<(l+1)**(k-2)
    return l
with open('K.csv') as f:
    data=list(csv.reader(f))[1:]
assert data[:2]==[['1','2','1','1',''],['2','3','1','2','4']]
data=[tuple(map(int,row)) for row in data[2:]]
assert [row[0] for row in data]==list(range(3,1001))
bound=max(limit(m,k) for m,k,*_ in data)
sieve=np.full(bound+1,True);sieve[:2]=False
for p in range(2,int(bound**.5)+1):
    if sieve[p]:sieve[p*p::p]=False
pr=np.flatnonzero(sieve)
fields=0; powers=0
with open('cases.txt','w') as f:
    for m,k,lo,hi,w in data:
        assert hi+lo==k and 1<=lo<=hi and k>=4
        levels=[]
        for p0 in pr[:np.searchsorted(pr,m+1)]:
            p=int(p0)
            if m%p==0:
                u=m
                while u%p==0:u//=p
                levels.append((4 if p==2 else p)*(m//u))
        powers+=len(levels)
        # Scan the entire prime interval, regardless of progression.
        cap=np.zeros(m+1,dtype=np.int64)
        for d in range(k+1,m+1):
            if m%d==0: cap[d]=limit(d,k)
        z=pr[:np.searchsorted(pr,cap[m]+1)]
        valid=z[(m%z!=0) & (z<=cap[np.gcd(z-1,m)])]
        fields+=len(valid)
        print(m,k,lo,hi,w,len(levels),len(valid),*levels,*valid,file=f)
print('Computed sieve limit',bound,'fields',fields,'ramified levels',powers)
