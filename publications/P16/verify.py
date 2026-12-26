"""Verify fixed-sign coverage at every modulus for each row, using Python 3.12."""
import csv
from collections import Counter
from math import gcd, isqrt
from pathlib import Path

def require(test, detail):
    if not test:
        raise ValueError(detail)

def factors(n):
    d = 2
    while d*d <= n:
        if n % d == 0:
            e = 0
            while n % d == 0:
                n //= d
                e += 1
            yield d, e
        d += 1
    if n > 1:
        yield n, 1

def divisors(fs):
    ans = [1]
    for p, e in fs:
        ans = [a * p**j for a in ans for j in range(e + 1)]
    return ans

def sieve(n):
    prime = bytearray([1]) * (n+1)
    prime[:2] = b'\0\0'
    for p in range(2, isqrt(n)+1):
        if prime[p]:
            prime[p*p::p] = bytes((n-p*p)//p+1)
    return prime

def step(S, H, N):
    t = 0
    for h in H:
        t |= S << h
    return (t | (t >> N)) & ((1 << N)-1)

def covers(N, H, length, splits):
    # H contains zero. Negation identifies splits i and length-i.
    if H == {0, 1}:
        return splits.copy() if length >= N-1 else set()
    if len(H) == 3 and H == {0, 1, N-1}:
        return splits.copy() if 2*length >= N-1 else set()
    full = (1 << N)-1
    sums = [1]
    symmetric = N-1 in H
    for _ in range(length if symmetric else length-1):
        sums.append(step(sums[-1], H, N))
        if sums[-1] == full:
            break
    if symmetric:
        return splits.copy() if sums[-1] == full else set()
    neg = {(-x) % N for x in H}
    good = set()
    for i in splits:
        j = length-i
        if j >= len(sums) or sums[j].bit_count()+sums[i].bit_count() > N:
            good.add(i)
            continue
        S = sums[j]
        for _ in range(i):
            S = step(S, neg, N)
            if S == full:
                good.add(i)
                break
    return good

def small_level(N, m):
    fs = list(factors(N))
    require(len(fs) == 1, ('modulus', N))
    p, e = fs[0]
    require(e <= m and m % p**max(0,e-1) == 0 or p == 2, ('level', m, N))
    if p == 2:
        require(m % 2 == 0 and N == 4*(m & -m), (m,N))
        return {0,1}
    return {pow(x,m,N) for x in range(p)}

def field_image(p, d, k):
    # Generate the full subgroup of order r, stopping if both two-term
    # orbit counts already certify every split by Cauchy-Davenport.
    r = (p-1)//d
    divis = [r//q for q,_ in factors(r)]
    for g in range(2,p):
        w = pow(g,d,p)
        if all(pow(w,a,p) != 1 for a in divis):
            break
    else:
        raise ValueError((p,d))
    need = (d - k%2 + k//2 - 1)//(k//2)
    plus = {1}
    minus = {1} if r%2 else plus
    H = {0}
    h = 1
    for _ in range(r):
        H.add(h)
        if len(plus)<need and h != p-1:
            plus.add(pow(1+h,r,p))
        if len(minus)<need and h != 1:
            minus.add(pow(1-h,r,p))
        if min(len(plus),len(minus)) >= need:
            return None
        h = h*w % p
    require(len(H) == r+1 and h == 1, (p,d,k))
    return H

def bound(m, fs, prime):
    B = 2
    if m%2 == 0:
        B = max(B, 4*(m & -m)-1)
    if prime[m+1] or prime[2*m+1]:
        B = max(B,m)
    for p,e in fs:
        for r in (1,2):
            if p > 2 and m*r == (p-1)*p**e:
                B = max(B, (p**(e+1)-1)//r)
    return B

def main():
    with Path(__file__).with_name('K.csv').open() as f:
        reader = csv.reader(f)
        require(next(reader)==['m','K','minimum_positive','maximum_positive','lower_modulus'],'columns')
        require(next(reader) == ['1','2','1','1',''], 'degree one')
        require(next(reader) == ['2','3','1','2','4'], 'degree two')
        rows = [tuple(map(int, row)) for row in reader]
    require([r[0] for r in rows] == list(range(3,1001)), 'degrees')
    cap = 22_000_000
    prime = sieve(cap)
    stats = Counter()
    balanced = []
    for m,k,lo,hi,N in rows:
        require(k>=4 and 1<=lo<=k//2 and hi==k-lo, ('row',m))
        require(not covers(N,small_level(N,m),k-1,set(range(1,(k-1)//2+1))),('lower',m))
        fs = list(factors(m))
        B = bound(m,fs,prime)
        require(B <= k <= max(B,(3*m-1)//4), ('bound',m))
        if k*4 >= 3*m:
            stats['top'] += 1
            require(k == B and lo == 1, ('large',m))
        good = set(range(1,k//2+1))
        for p,e in fs:
            n = 4*2**e if p==2 else p**(e+1)
            good &= covers(n,small_level(n,m),k,good)
        for d in divisors(fs):
            if d<=k:
                continue
            rhs = d**(2*k-2)
            require(cap**(k-2)>rhs, ('cap',m,d))
            for p in range(1+d,cap+1,d):
                if p**(k-2)>rhs:
                    break
                if not prime[p] or m%p==0 or gcd(m,p-1)!=d:
                    continue
                stats['field'] += 1
                H = field_image(p,d,k)
                if H is not None:
                    stats['direct'] += 1
                    good &= covers(p,H,k,good)
        require(good == set(range(lo,k//2+1)), ('splits',m,good))
        if lo>1:
            stats['restricted'] += 1
        if lo==hi:
            balanced.append(m)
    print('Degrees 3 to 1000:', len(rows))
    print('Field checks (with multiplicity):', stats['field'])
    print('Direct field checks:', stats['direct'])
    print('K >= 3m/4:', stats['top'])
    print('Restricted splits:', stats['restricted'])
    print('Only equal splits:', *balanced)
    R = {pow(i,94,283) for i in range(283)}
    print('Degree 94 modulo 283:', sorted(R))
    for k in (11,12):
        sizes = []
        for i in range(1,k//2+1):
            S = 1
            for j in range(k):
                S = step(S,R if j<i else {-x%283 for x in R},283)
            if k==12 and i==5:
                missing=[r for r in range(283) if not ((S>>r)&1)]
                require(missing==[159,203,204], 'three gaps')
            sizes.append(S.bit_count())
        print(k, 'terms:', *sizes)
    base=(6*44-2-4*238)%283
    require({base*h%283 for h in R if h}==set(missing) and base==159,'gap orbit')
    print('Missing for (5,7) modulo 283:',*missing)
    print('PASS')

if __name__ == '__main__':
    main()
