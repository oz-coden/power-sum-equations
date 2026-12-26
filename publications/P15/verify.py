"""Check cubic witnesses, the independent minimum search, and quartic residues."""
from pathlib import Path
from math import isqrt, gcd
from collections import Counter
from itertools import product
import csv
import subprocess

root = Path(__file__).resolve().parent

def require(ok, data):
    if not ok:
        raise ValueError(data)

def rows(name):
    seen = set()
    with (root / name).open() as f:
        reader = csv.reader(f)
        require(next(reader) == 'p,n,height,x,y,z,w'.split(','), name)
        for row in reader:
            p,n,h,x,y,z,w = map(int,row)
            require(p in (2,3) and -10000 <= n <= 10000 and (p,n) not in seen, row)
            require(0 <= min(x,y,z,w) and h==max(x,y,z,w), row)
            require(x**3+y**3+(2*p-5)*z**3-w**3 == n, row)
            seen.add((p,n))
            yield p,n,h,x,y,z,w

def check_lifts():
    # Count by repeated cyclic convolution, treating the all-even case separately.
    # The parity formula uses only subsets of indices, with binomial multiplicity.
    from math import comb
    checked = 0
    for n in [16,32,64,128,256]:
        tables = []
        for stride in (1,2):
            weights = Counter(pow(x,4,n) for x in range(0,n,stride))
            powers = [[1]+[0]*(n-1)]
            for _ in range(14):
                prev = powers[-1]
                powers.append([sum(w*prev[(i-u)%n] for u,w in weights.items()) for i in range(n)])
            tables.append(powers)
        for s in range(12,16):
            for a in range(1,s):
                b = s-a
                T = Counter()
                for i in range(a+1):
                    for j in range(b+1):
                        if i+j:
                            T[(i-j)%16] += comb(a,i)*comb(b,j)
                for c in range(n):
                    all_count, even_count = [sum(w*table[a][(z+c)%n] for z,w in enumerate(table[b]) if w)
                                             for table in tables]
                    require((all_count-even_count)*2**(s-4) == n**(s-1)*T[c%16],(n,a,b,c))
                    checked += 1
    print('Primitive quartic local counts checked:',checked)


def main():
    targets = range(-10000,10001)
    heights = {(p,n): h for p,n,h,*_ in rows('range.csv')}
    require(set(heights)==set(product([2,3],targets)), 'coverage')
    computed = subprocess.check_output([str(root / 'minima')], text=True)
    lines = computed.splitlines()
    require(len(lines)==len(heights), 'number of minima')
    for line in lines:
        p,n,h = map(int,line.split(','))
        require(heights.pop((p,n))==h and h<=1384, line)
    require(not heights,'missing minima')
    print('Verified minima:',len(lines))
    for p in [2,3]:
        H = {n:h for i,n,h,*_ in rows('range.csv') if i==p}
        top = max(H.values())
        print('p =',p,'max height',top,'at',*[n for n,h in H.items() if h==top])
        print('Missing at 20, 40, 80:',*[sum(h>d for h in H.values()) for d in (20,40,80)])
        print('Of the last group, +/-4 mod 9:',sum(h>80 and n%9 in (4,5) for n,h in H.items()))
    seeds = set()
    for p,n,h,x,y,z,w in rows('primitive.csv'):
        require(p==2,p)
        for i,j in [(z,w),(w,z)]:
            a,b=x-i,j-y
            D=a*b
            if D>0 and gcd(a,b)==1 and isqrt(D)**2!=D:
                require(4*n==a**3-b**3+3*(a*(x+i)**2-b*(y+j)**2),n)
                seeds.add(n)
                break
        else:
            raise ValueError(('invalid seed', n))
    require(seeds==set(targets),'seed coverage')
    print('Primitive Pell seeds:',len(seeds))
    types = Counter(sum(t)%9 for t in product((-1,0,1),repeat=4))
    print('Signed cube types (-4 to 4):',*[types[t%9] for t in range(-4,5)])
    require({x**4%16 for x in range(16)}=={0,1}, 'fourth powers')
    for s in range(12,16):
        for q in range(1,s):
            p=s-q
            patterns = Counter((i-j)%16 for i in range(p+1) for j in range(q+1) if i+j)
            require(set(patterns)=={n%16 for n in range(-q,p+1)},(s,q))
        print('Length',s,'admissible classes per mixed split:',len(patterns))
    check_lifts()
    def subsets(bases):
        return {sum(v**4 * bit for v,bit in zip(bases,flags))
                for flags in product((0,1),repeat=len(bases))}
    left=(2,3,4,5,7,22)
    right=(1,8,9,13,14,20)
    require(gcd(*left,*right)==1 and len(set(left+right))==12,'strict bases')
    require(max(subsets(left))==max(subsets(right))==237635,'quartic equality')
    require(subsets(left) & subsets(right)=={0,237635},'strict subset sums')
    print('Quartic zero example: common subset sums 0 237635')
    x,y,z,w=10,7,11,2
    a,b=x-z,w-y
    U,V=x+z,w+y
    U,V=9*U+abs(b)*4*V,abs(a)*4*U+9*V
    x,y,z,w=(U+a)//2,(V-b)//2,(U-a)//2,(V+b)//2
    require((x,y,z,w)==(184,85,185,80) and x**3+y**3-z**3-w**3==4,'Pell example')
    print('Pell example for 4: 184 85 185 80')
    print('PASS')

if __name__=='__main__':
    main()
