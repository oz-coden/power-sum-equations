"""Alternate verification of P15. Python 3.12 + NumPy. Run from the directory with range.csv."""
import csv
from pathlib import Path
from math import isqrt,gcd
from functools import lru_cache
import numpy as np
BASE=Path(__file__).resolve().parent
def load(name):
    with open(BASE/name) as f:
        records = csv.reader(f)
        check(next(records) == ['p','n','height','x','y','z','w'])
        seen = set()
        for row in records:
            p,n,h,x,y,z,w=map(int,row)
            check(p in (2,3) and -10000 <= n <= 10000 and (p,n) not in seen)
            seen.add((p,n))
            if h!=max(x,y,z,w) or min(x,y,z,w)<0 or x**3+y**3+(-1 if p==2 else 1)*z**3-w**3!=n: raise ValueError(row)
            yield p,n,h,x,y,z,w
        check(len(seen) == (40002 if name == 'range.csv' else 20001))
def check(ok):
    if not ok: raise AssertionError("audit error")
def pairs(k,sign):
    cube=np.arange(k+1,dtype=np.int64)**3
    # distinct indices up to symmetry for sums, all indices for differences. No compression.
    i,j=np.indices((k+1,k+1),dtype=np.int32)
    v=(cube[i]+sign*cube[j]).ravel()
    h=np.maximum(i,j).ravel()
    if sign==1:
        keep=(i<=j).ravel()
        v,h=v[keep],h[keep]
    order=np.argsort(v)
    return v[order],h[order]
def heights():
    data={(p,n):h for p,n,h,*_ in load('range.csv')}
    for p in [2,3]:
        want=np.array([data[p,i] for i in range(-10000,10001)])
        cap=int(np.max(want))
        a,h=pairs(cap,1)
        b,l=(a,h) if p==2 else pairs(cap,-1)
        # x^3+y^3 minus z^3+w^3 or w^3-z^3
        best=np.full(20001,cap+1)
        left=np.searchsorted(b,a-10000)
        right=np.searchsorted(b,a+10000,side='right')
        pairs_examined=0
        for lo in range(0,len(a),20000):
            idx=np.arange(lo,min(lo+20000,len(a)))
            lengths=right[idx]-left[idx]
            rows=np.repeat(idx,lengths)
            col=np.arange(len(rows))+np.repeat(left[idx]-np.cumsum(lengths)+lengths,lengths)
            np.minimum.at(best,a[rows]-b[col]+10000,np.maximum(h[rows],l[col]))
            pairs_examined+=len(rows)
        check(np.array_equal(want,best))
        print('positive',p,'height matches',len(best),'max',cap,'pair matches visited',pairs_examined)
@lru_cache(None)
def unit(d):
    # Continued fraction, then square only if parity requires it.
    a0=isqrt(d)
    u,v,a=0,1,a0
    h,k,t,s=0,1,1,0
    while True:
        h,k=k,h+a*k
        t,s=s,t+a*s
        if k*k-d*s*s==1:
            if s%2: k,s=k*k+d*s*s,2*k*s
            return k,s
        u=v*a-u
        v=(d-u*u)//v
        a=(a0+u)//v
def seeds():
    seen=set(); examples=set(); biggest=0
    for p,n,h,x,y,z,w in load('primitive.csv'):
        check(p==2 and n not in seen)
        for z1,w1 in [(w,z),(z,w)]:
            a,b=x-z1,w1-y
            d=a*b
            if d>0 and isqrt(d)**2!=d and gcd(a,b)==1: break
        else: raise ValueError(n)
        r,t=unit(d)
        check(r*r-d*t*t==1 and t%2==0 and r%2==1)
        U,V=x+z1,w1+y
        for step in range(2):
            U,V=r*U+abs(b)*t*V,abs(a)*t*U+r*V
            X,Z,Y,W=(U+a)//2,(U-a)//2,(V-b)//2,(V+b)//2
            check(min(X,Y,Z,W)>0 and X**3+Y**3-Z**3-W**3==n and gcd(X,Y,Z,W)==1)
            check(X-Z==a and W-Y==b and max(X,Y,Z,W)>h)
            h=max(X,Y,Z,W)
            biggest=max(biggest,len(str(h)))
            if n==4:examples.add((X,Y,Z,W))
        seen.add(n)
    check(seen==set(range(-10000,10001)))
    print('Pell seeds',len(seen),'new positive primitive tuples',2*len(seen),'max digits',biggest)
    print('target 4',sorted(examples))
def odd_lifts():
    for j in range(4,15):
        q=2**j
        for a in range(1,q,2):
            for sign in (1,-1):
                check((sign*((a+q//4)**4-a**4))%(2*q)==q)
        vals=[(a**4)%q for a in range(1,q,2)]
        check(set(vals)==set(range(1,q,16)) and all(v==8 for v in np.unique(vals,return_counts=True)[1]))
    print('Odd-coordinate lifts and fibres 2^4 through 2^14 OK')
if __name__=='__main__':
    heights()
    seeds()
    odd_lifts()
    print('PASS')
