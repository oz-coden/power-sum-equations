"""Dedicated finite-ring experiment contract, separate from Subject/search caps.

Unit-group coordinates + valuations + CRT compute exact image and fibers.
Only prime-power unit generation uses modular powers; full-base pow scanning is
reserved for the independent verifier, not this algorithm.
"""
from functools import lru_cache
from math import gcd,lcm,prod


def natural(v,name,low,high):
    if type(v) is not int or not low<=v<=high:raise ValueError(name+' outside dedicated residue contract')
    return v


def validate(m,M):
    natural(m,'residue degree',0,200);natural(M,'residue modulus',2,10_000)


@lru_cache(maxsize=12000)
def factors(N):
    out=[];d=2
    while d*d<=N:
        if N%d==0:
            a=0
            while N%d==0:N//=d;a+=1
            out.append((d,a))
        d+=1
    if N>1:out.append((N,1))
    return tuple(out)


def phi_prime(p,a):return (p-1)*p**(a-1)


def kernel(m,p,a):
    if p!=2:return gcd(m,phi_prime(p,a))
    return 1 if a==1 else gcd(m,2) if a==2 else gcd(m,2)*gcd(m,2**(a-2))


@lru_cache(maxsize=2000)
def primitive(p,a):
    N=p**a;order=phi_prime(p,a);divs=[r for r,_ in factors(order)]
    for g in range(1,N):
        if gcd(g,N)==1 and all(pow(g,order//r,N)!=1 for r in divs):return g
    raise ValueError('Expected cyclic unit group')


def unit_image(m,p,a):
    # Image subgroups depend on gcds, not the exponent's primality.
    if p==2 and a>=3:return _unit_image(p,a,gcd(m,2**(a-2)),gcd(m,2))
    return _unit_image(p,a,gcd(m,phi_prime(p,a)),1)


@lru_cache(maxsize=3000)
def _unit_image(p,a,d,dsign):
    N=p**a
    if p==2 and a>=3:
        order=2**(a-2)//d;h=pow(5,d,N);cyclic=[];v=1
        for _ in range(order):cyclic.append(v);v=v*h%N
        return tuple(sorted(cyclic if dsign==2 else cyclic+[(-x)%N for x in cyclic]))
    g=primitive(p,a);h=pow(g,d,N);order=phi_prime(p,a)//d;out=[];v=1
    for _ in range(order):out.append(v);v=v*h%N
    return tuple(sorted(out))


def prime_power_profile(m,p,a):
    N=p**a
    if m==0:return {1:N}
    out={0:p**(a-(a+m-1)//m)}
    for t in range((a-1)//m+1):
        b=a-m*t;K=kernel(m,p,b);fiber=K*p**((m-1)*t)
        for u in unit_image(m,p,b):out[p**(m*t)*u]=fiber
    if sum(out.values())!=N:raise RuntimeError('Prime-power partition invariant')
    return out


def profile(m,M):
    validate(m,M)
    if m==0:return {1:M}
    out={0:1};mod=1
    for p,a in factors(M):
        N=p**a;part=prime_power_profile(m,p,a);inverse=pow(mod,-1,N)
        out={(r+mod*(((s-r)*inverse)%N)):v*w for r,v in out.items() for s,w in part.items()};mod*=N
    return dict(sorted(out.items()))


def count_formula(m,M):
    validate(m,M)
    if m==0:return 1
    return prod(1+sum(phi_prime(p,a-m*t)//kernel(m,p,a-m*t) for t in range((a-1)//m+1)) for p,a in factors(M))


def periodic_contract(M):
    natural(M,'modulus',2,10000);fs=factors(M)
    lam=lcm(*(phi_prime(p,a) if p!=2 or a<=2 else 2**(a-2) for p,a in fs))
    return max(a for p,a in fs),lam


def valuation(n,p):
    if n==0:return None
    t=0
    while n%p==0:n//=p;t+=1
    return t


def sumset(A,B,M):return {(a+b)%M for a in A for b in B}


def reach(m,p,q,M):
    validate(m,M);natural(p,'positive terms',0,12);natural(q,'negative terms',0,12)
    R=set(profile(m,M));S={0}
    for sign,count in [(1,p),(-1,q)]:
        B={(sign*r)%M for r in R}
        for _ in range(count):
            S=sumset(S,B,M)
            if len(S)==M:return S
    return S


if __name__=='__main__':
    import argparse,json
    ap=argparse.ArgumentParser();ap.add_argument('m',type=int);ap.add_argument('modulus',type=int);a=ap.parse_args()
    f=profile(a.m,a.modulus);print(json.dumps({'m':a.m,'modulus':a.modulus,'residues':list(f),'fibers':[[r,str(v)] for r,v in f.items()],'count':len(f),'scope':'finite residue ring; no integer existence conclusion'}))
