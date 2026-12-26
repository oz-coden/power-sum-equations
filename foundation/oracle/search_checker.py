"""Independent finite replay: no imports from powersum or optimized solvers.

Successful replay certifies only the exact external Subject/bounds, under this
bounded checker, not code correctness or an infinite-domain conclusion.
"""
from itertools import product
from collections import Counter
from math import gcd, prod
from .subject_contract import parse_subject, number, require, power, verify_witness

REPLAY_CAP=200_000


def intervals(subject, bounds):
    n,p,q,c,H=parse_subject(subject); require(H is not None, 'Finite replay only')
    require(type(bounds) is list and len(bounds)==p+q,'Bounds dimension')
    low=1 if subject['domain']=='positive' else 0 if subject['domain']=='nonnegative' else -H
    for b in bounds:
        require(type(b) is list and len(b)==2 and all(type(v) is int for v in b),'Exact interval integers')
        require(low<=b[0]<=H+1 and low-1<=b[1]<=H and b[0]<=b[1]+1,'Closed interval/domain')
    return [range(a,b+1) for a,b in bounds]


def enumerate_set(subject,bounds):
    n,p,q,c,H=parse_subject(subject); ranges=intervals(subject,bounds)
    if any(not r for r in ranges): return set()
    require(prod(map(len,ranges))<=REPLAY_CAP,'Independent replay cap')
    out=set(); f=subject['filters']
    for z in product(*ranges):
        terms=[power(v,n) * (1 if i<p else -1) for i,v in enumerate(z)]
        if sum(terms)!=c: continue
        x,y=z[:p],z[p:]
        attrs={'nonzero':any(z),'primitive':bool(z) and gcd(*z)==1,
               'nontrivial':not(c==0 and Counter(x)==Counter(y)),
               'cancellation_reduced':not(set(x)&set(y)),
               'indecomposable':not any(sum(v for i,v in enumerate(terms) if mask>>i&1)==0 for mask in range(1,2**len(z)-1))}
        if any(need and not attrs[k] for k,need in f.items()):continue
        if subject['quotient']!='ordered':
            x,y=tuple(sorted(x)),tuple(sorted(y))
            if x+y != z:continue
            if subject['quotient']=='storage' and p==q and c==0 and x>y:continue
        out.add((x,y))
    return out


def check(record, expected_subject, expected_bounds):
    require(record['schema_version']=='3','Result version')
    require(record['subject']==expected_subject and record['bounds']==expected_bounds,'External scope binding')
    intervals(record['subject'],record['bounds'])
    ranges=intervals(expected_subject,expected_bounds); total=prod(r.stop-r.start for r in ranges)
    require(record['candidate_total']==str(total),'Candidate cardinality')
    require(type(record['complete']) is bool,'Exact completion boolean')
    allowed={'complete','solution_found','candidate_limit','time_limit','resource_limit','user_interrupt'}
    require(record['stop_reason'] in allowed and record['complete']==(record['stop_reason']=='complete'),'Completion/stop mismatch')
    require(record['mode'] in ('all','count','minimum','exists','one'),'Output mode')
    require(record['stop_reason']!='solution_found' or record['mode'] in ('exists','one'),'Invalid early exit')
    require(record['algorithm'] in ('direct','mitm_hash','mitm_sort','modular_dfs','symmetric'),'Algorithm')
    witnesses=set()
    require(type(record['solutions']) is list,'Solution list')
    for witness in record['solutions']:
        x,y=verify_witness(expected_subject,witness); z=x+y
        require(all(v in r for v,r in zip(z,ranges)),'Witness shard')
        require((x,y) not in witnesses,'Duplicate representative'); witnesses.add((x,y))
    if record['complete']:
        expected=enumerate_set(expected_subject,expected_bounds)
        require(witnesses==expected,'Incomplete/extra solution set')
    else:
        expected=None
        # Check canonicality without importing the optimized normalization.
        for x,y in witnesses:
            if expected_subject['quotient']!='ordered':
                require(x==tuple(sorted(x)) and y==tuple(sorted(y)),'Noncanonical representative')
                e=expected_subject['equation']
                require(not(expected_subject['quotient']=='storage' and e['p']==e['q'] and e['c']=='0') or x<=y,'Storage representative')
    require(record['stop_reason']!='solution_found' or bool(witnesses),'Early exit without witness')
    examined=number(record['examined'])
    work=number(record['work'])
    require(len(witnesses)<=examined<=total,'Examined range')
    cap=record['limits']['work']
    require(type(cap) is int and examined<=work<=cap,'Work accounting')
    require(0<=number(record['symmetry_rejected'])<=examined-len(witnesses),'Symmetry accounting')
    if record['algorithm']=='direct':
        require(work==examined and (not record['complete'] or examined==total),'Direct coverage')
    g=record['guarantee']; require(type(g) is dict and set(g)=={'lower','upper','infinite'} and g['infinite'] is False,'Exact guarantee fields/types')
    count=str(len(witnesses))
    require(g=={'lower':count,'upper':count if record['complete'] else None,'infinite':False},'Guarantee kind')
    require(record['existence']==('yes' if witnesses else 'no' if record['complete'] else 'unknown'),'Existence')
    hs=[max(map(abs,x+y)) for x,y in witnesses if x+y]
    minimum=str(min(hs)) if hs else None
    require(record['minimum_known_height']==minimum and type(record['minimum_proven_in_box']) is bool and record['minimum_proven_in_box']==record['complete'],'Minimum guarantee')
    if record['complete']:
        require(record['classified']==str(total) and record['unprocessed']=='0' and record['excluded_without_equation_evaluation']==str(total-examined),'Coverage accounting')
    else:
        require(record['classified'] is None and record['unprocessed'] is None and record['excluded_without_equation_evaluation'] is None,'Partial accounting must be unknown')
    return {'valid':True,'scope':'finite independent replay' if record['complete'] else 'witnesses only; unfinished scope',
            'candidate_total':str(total),'witnesses':len(witnesses),'complete':record['complete']}
