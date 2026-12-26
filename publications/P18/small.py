# SPDX-License-Identifier: MIT
"""Finite checks of the counting identities on small upward closed sets."""
from itertools import combinations
def nonempty(d,msg):
    if not d: raise ValueError(msg)
def check(A,B):
    pairs=list(zip(A,B))
    n=len(pairs)
    K=min(x+y for x,y in pairs)
    events=[A[t+1]+B[t]-1 for t in range(n-1)]
    sym=set(pairs)=={(b,a) for a,b in pairs}
    excess=0
    previous=0
    J=0
    for k in range(2,20):
        ok={i for i in range(1,k) if any(i>=a and k-i>=b for a,b in pairs)}
        nonempty(len(ok)==previous+J+sum(a+b==k for a,b in pairs),'padding')
        previous=len(ok)
        J=len(ok-{i+1 for i in ok})
        nonempty(J==sum(a+b<=k for a,b in pairs)-sum(x<=k for x in events),'events')
        if k>=K:
            excess+=J-1
            nonempty(1<=J<=min(n,K-n),'bound')
            if sym: nonempty((k//2 in ok)==bool(J%2),'parity')
    nonempty(n+excess==K-1,'sum')
    return int(sym)
tested=symmetric=0
for j in range(9):
    for a in combinations(range(2,10),j):
        for b in combinations(range(2,10),j):
            symmetric+=check((1,)+a,b[::-1]+(1,))
            tested+=1
print('boundary antichains',tested,'symmetric',symmetric)
