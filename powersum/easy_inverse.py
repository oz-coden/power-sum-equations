"""T307 positive-sum control: dominance-certified finite multiset recovery."""
from .v2 import integer


def root_floor(value, degree, maximum):
    integer(value,'root input',0);integer(degree,'degree',1);integer(maximum,'root bound',0)
    lo,hi=0,maximum+1
    while lo+1<hi:
        mid=(lo+hi)//2
        if mid**degree<=value:lo=mid
        else:hi=mid
    return lo


def recover(c,n,k,B):
    integer(c,'constant',0);integer(n,'degree',1);integer(k,'term count',1);integer(B,'base cap',1)
    if n>64 or B>10_000 or k>8:raise ValueError('Easy inverse resource cap')
    if any(t**n<=k*(t-1)**n for t in range(1,B+1)):raise ValueError('Dominance condition not satisfied')
    remaining=c;out=[]
    for _ in range(k):
        a=root_floor(remaining,n,B);out.append(a);remaining-=a**n
    return tuple(sorted(out)) if remaining==0 else None
