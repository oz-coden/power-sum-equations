# SPDX-License-Identifier: MIT
"""Second implementation. Uses Python integers and SymPy for primality."""
from math import gcd
from random import Random
from sympy import isprime
from hashlib import sha256
from itertools import count

DATA = [(13238,22,6619,[34198]), (21878,25,10939,[52167]),
        (35138,26,17569,[84060]), (47018,30,23509,[101390]),
        (189282,38,31547,[116588,371776]),
        (1281594,62,213599,[658137,2048057])]

def check(x):
    if not x:
        raise ValueError('cross-check failed')

def square(m,q):
    n=q**2
    w=q*(q-1)//gcd(m,q*(q-1))
    roots={pow(x,m,n) for x in range(1,q)}
    check(len(roots)==w)
    tags=set()
    for x in sorted(roots,reverse=True):
        for y in roots:
            if (1+x+y)%q:
                tags.add(pow(1+x+y,w,n))
        if len(tags)*w*2>n:
            return len(tags)
    raise ValueError(n)

def blocks(m,k,p,r):
    # Try three-term sums in a fixed order, then longer sums of powers.
    # Do not use a rounded threshold or C++ modular arithmetic.
    d=(p-1)//r
    if r<=7:
        return False
    for s in (3,4,5,6,7,8,9,10,11,12,13):
        c=min(i//s+(k-i)//s for i in range(1,k)) if s>3 else (k-2)//3
        if c<2:
            break
        limit=r*r*p**c
        def enough(b):
            return b*c>=d or ((b*r+1)*r)**c>limit
        if s==3 and not enough(min(3300,(r+1)*(r+2)//2)):
            continue
        tags=set()
        if s==3:
            root=[0]
            for a in range(1,81):
                u=pow(a,m,p)
                root.append(u)
                for v in root:
                    z=(1+u+v)%p
                    if z:
                        tags.add(pow(z,r,p))
                        if enough(len(tags)):
                            return True
        else:
            rnd=Random(p+s)
            pool=[0]+[pow(a,m,p) for a in range(1,171)]
            for j in range(3*((d+c-1)//c)):
                z=sum(rnd.choice(pool) for _ in range(s))%p
                if z:
                    tags.add(pow(z,r,p))
                    if enough(len(tags)):
                        return True
    return False

def step(B,H,p,mask):
    V=B
    for h in H:
        V|=(B<<h)|(B>>(p-h))
    return V&mask

def subgroup(p,r):
    # Use a generator of order r, found by a search independent of the BFS.
    for a in count(2):
        g=pow(a,(p-1)//r,p)
        H={pow(g,j,p) for j in range(r)}
        if len(H)==r:
            return sorted(H)

def residual(k,p,r):
    H=subgroup(p,r)
    allbits=(1<<p)-1
    A=1
    for t in range(1,(k+1)//2+1):
        A=step(A,H,p,allbits)
        if A==allbits:
            return
    B=1
    for i in range(1,k//2+1):
        B=step(B,H,p,allbits)
        S=B
        for j in range(k-i):
            S=step(S,[p-h for h in H],p,allbits)
            if S==allbits:
                break
        check(S==allbits)

def distinguished(m,k):
    p=5*m+1
    H=subgroup(p,5)
    neg=[p-h for h in H]
    mask=(1<<p)-1
    pairs=set()
    A=1
    holes={}
    best=p
    for i in count(1):
        A=step(A,H,p,mask)
        S=A
        for j in count(1):
            S=step(S,neg,p,mask)
            if i+j==k and i<=j:
                holes[i]=mask^S
            if S==mask:
                break
        if j<best and i<=j:
            pairs.update([(i,j),(j,i)])
        best=j
        if j<=i:
            break
    print(' corners',*('%d,%d'%t for t in sorted(pairs)))
    check(min(i+j for i,j in pairs)==k)
    if m==13238:
        S=1
        for hlist in [H]*11+[neg]*11:
            S=step(S,hlist,p,mask)
        omitted=[x for x in range(p) if (mask^S)>>x&1]
        check(len(omitted)==10 and omitted[0]==2318)
        print(' balanced omissions',*omitted)
    if m in (189282,1281594):
        ids=[17,19] if m==189282 else [26,28,30]
        half=(p+1)//2
        for i in ids:
            delta=126600 if m==189282 else 924565
            want={((k//2-i+a)*half*h)%p for a in [-delta,delta] for h in H}
            check(len(want)==10 and holes[i]==sum(1<<x for x in want))
        print(' orbit identities checked through symmetry',ids)

def main():
    for m,k,q,bounds in DATA:
        check(isprime(q) and m in (2*q,6*q))
        print('m',m,'q^2 tags',square(m,q),flush=True)
        for d,L in zip(sorted({2*q,m}),bounds,strict=True):
            check(L**(k-2)<=d**k<(L+1)**(k-2))
            remaining=[]
            primes=[d*r+1 for r in range(1,L+1) if gcd(d*r,m)==d and isprime(d*r+1)]
            digest=sha256(''.join(f'{p}\n' for p in primes).encode()).hexdigest()
            print(' d',d,'primes',len(primes),'sha256',digest,flush=True)
            if d==m:
                check(5*m+1 in primes)
            for p in primes:
                r=(p-1)//d
                if not blocks(m,k,p,r):
                    remaining.append(p)
                    if p!=5*m+1:
                        residual(k,p,r)
            print(' direct',remaining,flush=True)
        distinguished(m,k)
    print('PASS')

if __name__=='__main__':
    main()
