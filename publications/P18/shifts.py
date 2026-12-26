# SPDX-License-Identifier: MIT
"""Local order-five checks by cyclic bit sets and pair sums."""
from itertools import combinations

def extend(bits,shifts,p,mask):
    y=0
    for s in shifts:
        h=s%p
        y |= (bits<<h) | (bits>>(p-h))
    return y&mask

def omitted(bits,mask):
    x=mask^bits
    if x.bit_count()>100:
        raise ValueError('unexpected size')
    indices=[]
    while x:
        z=x&-x
        indices.append(z.bit_length()-1)
        x^=z
    return indices

def row(p,i,j):
    z=next(a for a in (pow(x,(p-1)//5,p) for x in range(2,p)) if a!=1)
    H=sorted(pow(z,t,p) for t in range(5))
    B=[x+y for x,y in combinations(H,2)]
    mask=(1<<p)-1
    def pos(S):
        return extend(S,[0]+H,p,mask)
    def neg(S):
        return extend(S,[0]+[-x for x in H],p,mask)
    A=1
    for _ in range(i-2):
        A=pos(A)
    for _ in range(j-2):
        A=neg(A)
    S=neg(neg(pos(pos(A))))
    T=S | extend(pos(A),B,p,mask) | extend(neg(A),[-x for x in B],p,mask)
    ordinary,relaxed=omitted(S,mask),omitted(T,mask)
    if p==66191 and (i,j)==(11,11):
        x=[-3,3,3,-9,3]
        if sum(a*b for a,b in zip(x,H))%p!=2318 or set(ordinary)!={s*2318*h%p for s in (-1,1) for h in H}:
            raise ValueError('example')
    if p in (946411,6407971) and i+j in (38,62) and i!=24:
        u=63300 if i+j==38 else 924565*pow(2,-1,p)
        if set(ordinary)!={((j-i)*pow(4,-1,p)+s*u)*h%p for s in (-1,1) for h in H}:
            raise ValueError('orbit')
    if p==6407971 and (i,j)==(19,55) and set(relaxed)!={86778*h%p for h in H}:
        raise ValueError("remaining orbit")
    print(p,i,j,len(ordinary),len(relaxed),*ordinary,'/',*relaxed)

for p,k,indices in [(66191,22,[10,11]),(946411,38,[17,19]),
                    (6407971,62,[24,26,28,30]),(6407971,74,[18,19])]:
    for i in indices:
        row(p,i,k-i)
