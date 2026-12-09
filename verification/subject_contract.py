"""Independent v2 checker contract. No imports from the generating powersum code."""
from collections import Counter
from math import gcd
import re

FILTERS={'nonzero','primitive','nontrivial','cancellation_reduced','indecomposable'}


def require(yes,message):
    if not yes:raise ValueError(message)


def number(s):
    require(type(s) is str and len(s)<=4096 and re.fullmatch(r'0|-?[1-9][0-9]*',s) is not None,'Decimal string')
    return int(s)


def natural(n):
    require(type(n) is int and n>=0,'Natural integer type')
    return n


def parse_subject(s):
    require(type(s) is dict and set(s)=={'schema_version','zero_power','equation','domain','height','quotient','filters'},'Subject fields')
    require(s['schema_version']=='2' and s['zero_power']=='one','Subject convention')
    e=s['equation'];f=s['filters']
    require(type(e) is dict and set(e)=={'n','p','q','c'},'Equation fields')
    n,p,q=(natural(e[k]) for k in ('n','p','q'));c=number(e['c'])
    require(n<=64 and p+q<=8,'Checker reference cap')
    require(type(s['domain']) is str and s['domain'] in ['positive','nonnegative','integer'],'Domain')
    H=None if s['height'] is None else number(s['height']);require(H is None or H>=0,'Height')
    require(s['quotient'] in ['ordered','side','storage'],'Quotient')
    require(type(f) is dict and set(f)==FILTERS and all(type(v) is bool for v in f.values()),'Filter flags')
    return n,p,q,c,H


def power(a,n):
    result=1
    for _ in range(n):result*=a
    return result


def verify_witness(s,witness):
    n,p,q,c,H=parse_subject(s)
    require(type(witness) is list and len(witness)==2 and all(type(a) is list for a in witness),'Witness pair')
    x,y=[tuple(number(v) for v in values) for values in witness]
    require(len(x)==p and len(y)==q,'Witness counts')
    a=(*x,*y)
    require(all(s['domain']=='integer' or v>=int(s['domain']=='positive') for v in a),'Witness domain')
    require(H is None or all(abs(v)<=H for v in a),'Witness height')
    terms=[power(v,n) for v in x]+[-power(v,n) for v in y]
    require(sum(terms)==c,'Witness equation')
    values={'nonzero':any(a),'primitive':bool(a) and gcd(*a)==1,
            'nontrivial':not(c==0 and Counter(x)==Counter(y)),
            'cancellation_reduced':not bool(set(x)&set(y)),
            'indecomposable':not any(sum(terms[i] for i in range(p+q) if mask>>i&1)==0 for mask in range(1,(1<<(p+q))-1))}
    require(all(not need or values[k] for k,need in s['filters'].items()),'Witness filter')
    return x,y
