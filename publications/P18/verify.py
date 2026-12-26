# SPDX-License-Identifier: MIT
"""Universal reduction and verification of all six profiles. Python 3.10+."""
from collections import Counter
from math import isqrt, gcd
from hashlib import sha256
from pathlib import Path
import subprocess

CASES = [(13238,22,20),(21878,25,22),(35138,26,23),(47018,30,27),
         (189282,38,34),(1281594,62,53)]

def require(test, msg):
    if not test:
        raise RuntimeError(str(msg))

def primes(n):
    table = bytearray([1]) * (n+1)
    for a in range(2, n+1):
        if table[a]:
            yield a
            table[a*a::a] = bytes(max(0, (n-a*a)//a+1))

def candidates(m, k, d):
    low, high = 1, 2
    while high**(k-2) <= d**k:
        high *= 2
    while high-low > 1:
        mid = (low+high)//2
        if mid**(k-2) <= d**k:
            low = mid
        else:
            high = mid
    L = low
    require(L**(k-2) <= d**k < (L+1)**(k-2), 'boundary')
    require(L < 3_000_000 and d*L < 4_000_000_000_000, 'C++ input range')
    bits = bytearray([1]) * (L+1)
    for a in primes(isqrt(d*L+1)):
        if d % a:
            r = -pow(d,-1,a) % a
            if d*r+1 == a:
                r += a
            bits[r::a] = bytes(max(0,(L-r)//a+1))
    return L,[r for r in range(1,L+1) if bits[r] and gcd(m,d*r)==d]

def screen(m,k,d):
    L,rs = candidates(m,k,d)
    data = ''.join(f'{d} {k} {r}\n' for r in rs)
    proc = subprocess.run([str(Path(__file__).with_name('blocks').resolve())],
                          input=data,text=True,capture_output=True,check=True)
    sizes = [int(x) for x in proc.stdout.split()]
    require(len(sizes)==len(rs) and set(sizes)<={0,3,5,7,9,11,13}, 'block output')
    print(' d',d,'L',L,'primes',len(rs),'block counts',sorted(Counter(sizes).items()))
    print(' primes sha256',sha256(''.join(f'{d*r+1}\n' for r in rs).encode()).hexdigest())
    return [d*r+1 for r,s in zip(rs,sizes) if s==0]

def square(m,q):
    N,w = q*q,(q-1)//2
    require(gcd(m,q*(q-1))==2*q, 'unit index')
    powers = [pow(x,m,N) for x in range(1,q)]
    tags = set()
    for x in powers:
        for y in powers:
            z = (1+x+y) % N
            if z%q:
                tags.add(pow(z,w,N))
        if 2*w*len(tags)>N:
            print(' q',q,'unit tags',len(tags),'lower bound',w*len(tags),'mod',N)
            return
    raise RuntimeError(q)

def thresholds(m,k,ps):
    data = ''.join(f'{m} {k} {p}\n' for p in ps)
    proc = subprocess.run([str(Path(__file__).with_name('exact').resolve())],
                          input=data,text=True,capture_output=True,check=True)
    rows = [list(map(int,line.split())) for line in proc.stdout.splitlines()]
    require([row[0] for row in rows]==ps, 'exact output')
    require(5*m+1 in ps, 'distinguished prime')
    for p,radius,*f in rows:
        if p==5*m+1:
            require(f and f[-1]==1, 'end point')
            answer=f
        elif radius <= (k+1)//2:
            print(' direct',p,'one sign suffices in',radius)
        else:
            require((len(f)==k//2 or f[-1]==1) and
                    all(i+y<=k for i,y in enumerate(f,1)), (p,f))
            print(' direct',p,'thresholds',*f)
    return answer

def runs(nums):
    result=[]
    for u in nums:
        if result and result[-1][1]+1==u:
            result[-1]=(result[-1][0],u)
        else:
            result.append((u,u))
    return result

def profile(m,K,P,f):
    require(all(a>=b>=1 for a,b in zip(f,f[1:])), 'monotonicity')
    pairs=[(i,y) for i,y in enumerate(f,1) if i==1 or f[i-2]>y]
    require(len(pairs)==P and pairs==[(y,x) for x,y in pairs[::-1]], 'corners')
    require(min(x+y for x,y in pairs)==K, 'minimum')
    print(' p*',5*m+1,'K',K,'P',P)
    print(' pairs',*('%d,%d'%t for t in pairs))
    def covers(i,j):
        return i>=1 and j>=1 and (i>=len(f) or j>=f[i-1])
    born = [x+y for x,y in pairs]
    joins = [v+y-1 for (_,y),(v,_) in zip(pairs,pairs[1:])]
    require(all(v-x<=4 and y-w<=4 for (x,y),(v,w) in zip(pairs,pairs[1:])), 'steps')
    total=0
    last=0
    balanced=None
    for k in range(K-1, max(born+joins)+2):
        A=[i for i in range(1,k) if covers(i,k-i)]
        intervals=runs(A)
        J=len(intervals)
        require(J==sum(t<=k for t in born)-sum(t<=k for t in joins), 'events')
        require((k//2 in A)==bool(J%2), 'parity')
        if J%2 and balanced is None:
            balanced=k
        if k>=K:
            total+=J-1
            require(len(A)==last+born.count(k), 'padding')
        last=len(A)+J
        if J>1 or k in (K,K+1,K+2) or (m==1281594 and k in (73,75)):
            print(' length',k,'runs',intervals)
    require(total+P==K-1, 'sum')
    print(' excess',total,'first balanced',balanced)

def main():
    for m,k,P in CASES:
        print('m',m)
        q=m//(6 if m%3==0 else 2)
        require(m in (2*q,6*q) and q>3 and all(q%a for a in range(2,isqrt(q)+1)), q)
        square(m,q)
        ps=[]
        for d in sorted({2*q,m}):
            ps.extend(screen(m,k,d))
        f=thresholds(m,k,ps)
        profile(m,k,P,f)
    print('PASS')

if __name__=='__main__':
    main()
