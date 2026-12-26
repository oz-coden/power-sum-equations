"""Current research contract: nonnegative bases and 0**0 = 1 (version 2).

The original powersum.model remains the explicit Phase 1 compatibility API.
"""
from dataclasses import dataclass, replace
from itertools import product
from math import gcd
import re
from .model import Equation as LegacyEquation
from .model import (properties, normal_form, side_orbit, count_solutions, exchange,
                    scale, gcd_reduce, cancel_common, append_common)


def integer(value, name='integer', minimum=None):
    if type(value) is not int or minimum is not None and value < minimum:
        raise ValueError(name+' has an invalid exact integer type or range')
    return value


def decimal(text):
    if type(text) is not str or not re.fullmatch(r'0|-?[1-9][0-9]*',text):
        raise ValueError('Canonical decimal string required')
    return int(text)


@dataclass(frozen=True)
class Equation(LegacyEquation):
    domain: str = 'nonnegative'

    def __post_init__(self):
        if type(self.domain) is not str:raise ValueError('Domain must be a string')
        super().__post_init__()

    def validate_bases(self, x, y):
        if len(x)!=self.p or len(y)!=self.q:raise ValueError('Wrong term counts')
        for a in (*x,*y):
            integer(a,'base')
            if self.domain=='positive' and a<=0 or self.domain=='nonnegative' and a<0:
                raise ValueError('Base outside domain')
        # Exact Python exponentiation agrees with this explicit v2 convention at 0**0.


def box_values(eq,H):
    integer(H,'height',0)
    return range(1,H+1) if eq.domain=='positive' else range(H+1) if eq.domain=='nonnegative' else range(-H,H+1)


def reference_solutions(eq,H,candidate_cap=100_000):
    integer(candidate_cap,'candidate cap',0)
    values=box_values(eq,H)
    if (values.stop-values.start)**eq.k>candidate_cap:raise ValueError('Small reference box cap exceeded')
    return {(z[:eq.p],z[eq.p:]) for z in product(values,repeat=eq.k) if eq.is_solution(z[:eq.p],z[eq.p:])}


FILTERS=('nonzero','primitive','nontrivial','cancellation_reduced','indecomposable')


@dataclass(frozen=True)
class Subject:
    equation: Equation
    height: int | None = None
    quotient: str = 'ordered'
    nonzero: bool = False
    primitive: bool = False
    nontrivial: bool = False
    cancellation_reduced: bool = False
    indecomposable: bool = False

    def __post_init__(self):
        if type(self.equation) is not Equation:raise ValueError('Version 2 Equation required')
        if self.height is not None:integer(self.height,'height',0)
        if self.quotient not in ('ordered','side','storage'):raise ValueError('Unknown quotient')
        if any(type(getattr(self,k)) is not bool for k in FILTERS):raise ValueError('Filters must be booleans; false means unrestricted')

    def contains(self,x,y):
        e=self.equation
        if not e.is_solution(x,y):return False
        if self.height is not None and any(abs(a)>self.height for a in (*x,*y)):return False
        attributes=properties(e,x,y)
        attributes['nonzero']=any(a!=0 for a in (*x,*y))
        return all(not getattr(self,k) or attributes[k] is True for k in FILTERS)

    def key(self,x,y):
        if self.quotient=='ordered':return tuple(x),tuple(y)
        return side_orbit(x,y) if self.quotient=='side' else normal_form(self.equation,x,y)

    def to_dict(self):
        e=self.equation
        return {'schema_version':'2','zero_power':'one','equation':{'n':e.n,'p':e.p,'q':e.q,'c':str(e.c)},
                'domain':e.domain,'height':None if self.height is None else str(self.height),'quotient':self.quotient,
                'filters':{k:getattr(self,k) for k in FILTERS}}

    @classmethod
    def from_dict(cls,value):
        if type(value) is not dict or set(value)!={'schema_version','zero_power','equation','domain','height','quotient','filters'}:
            raise ValueError('Subject fields')
        if value['schema_version']!='2' or value['zero_power']!='one':raise ValueError('Subject semantics mismatch')
        e=value['equation'];f=value['filters']
        if type(e) is not dict or set(e)!={'n','p','q','c'} or type(f) is not dict or set(f)!=set(FILTERS):raise ValueError('Equation/filter fields')
        eq=Equation(e['n'],e['p'],e['q'],decimal(e['c']),value['domain'])
        return cls(eq,None if value['height'] is None else decimal(value['height']),value['quotient'],**f)


def count(subject):
    if subject.height is None:raise ValueError('Reference enumeration needs a finite box')
    return len({subject.key(*s) for s in reference_solutions(subject.equation,subject.height) if subject.contains(*s)})


def pad_zero(eq,x,y,a,b):
    """T205 injection. Empty height/gcd become zero only if a term is added.

    Nonempty sources preserve their height/gcd. Empty sources with no padding
    stay empty with undefined (None) attributes. Nonzero membership is preserved.
    """
    integer(a,'positive-side padding',0);integer(b,'negative-side padding',0)
    if eq.n<1 or eq.domain=='positive' or not eq.is_solution(x,y):raise ValueError('Zero padding requires positive degree and a zero-admitting domain')
    return replace(eq,p=eq.p+a,q=eq.q+b),tuple(x)+(0,)*a,tuple(y)+(0,)*b


def remove_zero(eq,x,y):
    if eq.n<1 or not eq.is_solution(x,y):raise ValueError('Zero removal requires positive degree solution')
    a,b=tuple(v for v in x if v),tuple(v for v in y if v)
    return replace(eq,p=len(a),q=len(b)),a,b


def compose(e1,x1,y1,e2,x2,y2):
    if e1.n!=e2.n or e1.domain!=e2.domain or not e1.is_solution(x1,y1) or not e2.is_solution(x2,y2):raise ValueError('Composition contracts differ')
    return replace(e1,p=e1.p+e2.p,q=e1.q+e2.q,c=e1.c+e2.c),tuple(x1)+tuple(x2),tuple(y1)+tuple(y2)


def append_single(eq,x,y,t,sign=1):
    integer(t,'base');integer(sign,'sign')
    if sign not in (-1,1) or not eq.is_solution(x,y):raise ValueError('Single-term contract')
    new=replace(eq,p=eq.p+(sign==1),q=eq.q+(sign==-1),c=eq.c+sign*t**eq.n)
    a,b=(tuple(x)+(t,),tuple(y)) if sign==1 else (tuple(x),tuple(y)+(t,))
    new.validate_bases(a,b)
    return new,a,b


def lower_degree(eq,x,y,d):
    integer(d,'degree divisor',1)
    if eq.n%d or not eq.is_solution(x,y) or eq.domain=='integer':raise ValueError('Nonnegative/positive degree-lowering contract')
    return replace(eq,n=eq.n//d),tuple(a**d for a in x),tuple(a**d for a in y)


def nth_root(value,n):
    integer(value,'root argument',0);integer(n,'root degree',1)
    if value<2:return value
    if n>value.bit_length():return 1
    lo,hi=0,1<<((value.bit_length()+n-1)//n)
    while lo<hi:
        mid=(lo+hi+1)//2
        if mid**n<=value:lo=mid
        else:hi=mid-1
    return lo


def lift_degree(eq,x,y,d):
    integer(d,'degree multiplier',1)
    if eq.domain=='integer' or not eq.is_solution(x,y):raise ValueError('Nonnegative/positive solution required')
    roots=[nth_root(a,d) for a in (*x,*y)]
    if any(r**d!=a for r,a in zip(roots,(*x,*y))):raise ValueError('Every base must be a perfect d-th power')
    return replace(eq,n=d*eq.n),tuple(roots[:eq.p]),tuple(roots[eq.p:])


def linear_count(p,q,c,H):
    from math import comb
    for v in (p,q,H):integer(v,'count parameter',0)
    integer(c,'constant')
    k=p+q
    if not k:return int(c==0)
    T=c+q*H
    return sum((-1)**j*comb(k,j)*comb(T-j*(H+1)+k-1,k-1) for j in range(k+1) if T-j*(H+1)>=0)


def gcd_reduce(eq,x,y):
    if not eq.k or not eq.is_solution(x,y):raise ValueError('Nonempty solution required')
    g=gcd(*x,*y)
    if g==0:raise ValueError('All-zero tuple has no primitive representative')
    return replace(eq,c=eq.c//g**eq.n),tuple(a//g for a in x),tuple(a//g for a in y)
