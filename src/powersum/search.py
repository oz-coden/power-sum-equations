"""Bounded exact finite-box searches. No global nonexistence conclusions.

Optimized algorithms share Subject filtering, but not the independent replay
oracle in verification/search_checker.py. All partial-sum collisions are kept.
"""
from collections import defaultdict, Counter
from dataclasses import dataclass, asdict
from itertools import product, combinations_with_replacement
from math import factorial, prod
import time
from .v2 import Subject, integer, box_values

ALGORITHMS = ('direct', 'mitm_hash', 'mitm_sort', 'modular_dfs', 'symmetric')
MAX_CANDIDATES = 2_000_000
MAX_POWER_BITS = 4096


@dataclass(frozen=True)
class Limits:
    work: int = 5_000_000
    seconds: float = 30.0
    entries: int = 200_000

    def validate(self):
        integer(self.work, 'work cap', 0); integer(self.entries, 'entry cap', 0)
        if type(self.seconds) not in (int, float) or not 0 <= self.seconds <= 120:
            raise ValueError('Time cap must be finite, at most 120 seconds')


class Stopped(Exception):
    pass


def orbit_size(x, y):
    """Same-side orbit weight, including repeated bases."""
    return prod(factorial(len(side)) // prod(factorial(v) for v in Counter(side).values()) for side in (x, y))


def arithmetic_bound(subject):
    if type(subject) is not Subject: raise ValueError('Exact Subject required')
    e = subject.equation; H = subject.height
    if e.n>64 or e.k>8 or H is not None and max(1,H).bit_length()*max(1,e.n)>MAX_POWER_BITS: raise ValueError('Arithmetic reference cap')
    if H is None: raise ValueError('Finite height required')
    # Every signed partial sum has absolute value <= k * max(1,H**m).
    a = max(1, H**e.n)
    return {'power_abs': str(a), 'sum_abs': str(e.k*a),
            'signed_bits': max(1, (e.k*a).bit_length()+1), 'arithmetic': 'Python arbitrary precision'}


def validate(subject, bounds=None):
    if type(subject) is not Subject: raise ValueError('Exact v2 Subject required')
    if subject.height is None: raise ValueError('Finite box only')
    e = subject.equation
    if e.n > 64 or e.k > 8: raise ValueError('Search/checker contract: m<=64, k<=8')
    if len(str(e.c)) > 4096: raise ValueError('Target decimal size cap')
    values = box_values(e, subject.height)
    default = [(values.start, values.stop-1)] * e.k
    if bounds is None: bounds = default
    if type(bounds) not in (list, tuple) or len(bounds) != e.k: raise ValueError('Bounds dimensions')
    checked = []
    for pair, (low, high) in zip(bounds, default):
        if type(pair) not in (list, tuple) or len(pair) != 2: raise ValueError('Closed interval pair')
        a, b = pair; integer(a); integer(b)
        # Adjacent reversed endpoints denote an empty interval.
        if not (low <= a <= high+1 and low-1 <= b <= high and a <= b+1): raise ValueError('Bounds outside Subject')
        checked.append((a, b))
    total = prod(max(0, b-a+1) for a, b in checked)
    if total > MAX_CANDIDATES: raise ValueError('Finite candidate cap exceeded')
    if max(1, subject.height).bit_length()*max(1, e.n) > MAX_POWER_BITS: raise ValueError('Power size cap')
    return checked, total


def validate_options(algorithm, mode, moduli):
    if algorithm not in ALGORITHMS or mode not in ('all', 'count', 'minimum', 'exists', 'one'): raise ValueError('Algorithm/output mode')
    if type(moduli) not in (tuple, list) or len(moduli) > 8 or any(type(m) is not int or not 2 <= m <= 512 for m in moduli): raise ValueError('Modulus contract')
    if len(set(moduli)) != len(moduli): raise ValueError('Duplicate modulus')


def _representatives(bounds, ordered, floor=None):
    """Generate sorted multisets realizable in these coordinate intervals."""
    if not bounds:
        yield ()
        return
    lo, hi = bounds[0]
    if all(pair == bounds[0] for pair in bounds):
        start = lo if floor is None else max(lo, floor)
        yield from combinations_with_replacement(range(start, hi+1), len(bounds))
        return
    # An ordered tuple can assign its smallest value to any eligible slot.
    # Choose the earliest upper bound. Swapping this slot with the one
    # holding the minimum preserves both intervals and avoids duplicates.
    start = min(a for a, _ in bounds) if ordered else lo
    if floor is not None:
        start = max(start, floor)
    for v in range(start, min(b for _, b in bounds)+1):
        i = 0
        if ordered:
            eligible = (j for j, (a, _) in enumerate(bounds) if a <= v)
            i = min(eligible, key=lambda j: bounds[j][1])
        for tail in _representatives(bounds[:i] + bounds[i+1:], ordered, v):
            yield (v,) + tail


def _assignments(values, bounds):
    """Expand distinct permutations lazily in coordinate order."""
    if not values:
        yield ()
        return
    lo, hi = bounds[0]
    for i, v in enumerate(values):
        if lo <= v <= hi and (not i or v != values[i-1]):
            for tail in _assignments(values[:i] + values[i+1:], bounds[1:]):
                yield (v,) + tail


def solve(subject, algorithm='direct', *, bounds=None, mode='all', moduli=(7, 8, 9), limits=None, cancel=None):
    """Return exact representatives plus explicit completeness/censoring status.

    count and minimum currently retain all representatives before aggregation.
    existence/one deliberately stop on the first witness; never report exact
    cardinality or complete coverage in that case.
    """
    started = time.perf_counter(); cpu = time.process_time()
    bounds, total = validate(subject, bounds); limits = Limits() if limits is None else limits
    if type(limits) is not Limits: raise ValueError('Limits type')
    limits.validate()
    validate_options(algorithm, mode, moduli)
    e = subject.equation; k = e.k; ranges = [range(a,b+1) for a,b in bounds]
    signs = [1]*e.p+[-1]*e.q; results = set(); work = examined = matches = symmetry_rejected = 0
    pruning = {str(m): 0 for m in moduli}; pruned_leaves = 0
    phases = {key: 0.0 for key in ['power_table','conditions','preprocess','partial_sums','search','aggregation']}
    def tick(amount=1):
        nonlocal work
        if cancel is not None and cancel(): raise Stopped('user_interrupt')
        if time.perf_counter()-started >= limits.seconds: raise Stopped('time_limit')
        if work+amount > limits.work: raise Stopped('candidate_limit')
        work += amount
    def canonical(z):
        if subject.quotient == 'ordered': return True
        x,y = z[:e.p],z[e.p:]
        return (tuple(sorted(x))==x and tuple(sorted(y))==y and
                (subject.quotient!='storage' or e.p!=e.q or e.c!=0 or x<=y))
    def accept(z):
        nonlocal examined, matches, symmetry_rejected
        tick(); examined += 1
        if not canonical(z): symmetry_rejected += 1; return
        x,y = z[:e.p], z[e.p:]
        if subject.contains(x,y):
            if len(results) >= limits.entries: raise Stopped('resource_limit')
            results.add((x,y)); matches += 1
            if mode in ('exists','one'): raise Stopped('solution_found')
    setup_limited = total > 0 and (limits.entries == 0 or sum(map(len,ranges)) > limits.entries)
    stage = time.perf_counter()
    table = []
    if total and not setup_limited and algorithm not in ('direct', 'symmetric'):
        table = [{v: v**e.n for v in vals} for vals in ranges]
    phases['power_table'] = time.perf_counter()-stage
    suffix = {}
    if algorithm == 'modular_dfs' and total and not setup_limited:
        stage=time.perf_counter()
        for m in moduli:
            rows=[set() for _ in range(k+1)]; rows[k]={0}
            for i in range(k-1,-1,-1):
                residues={signs[i]*table[i][v]%m for v in ranges[i]}
                rows[i]={(a+b)%m for a in residues for b in rows[i+1]}
            suffix[m]=rows
        phases['conditions']=time.perf_counter()-stage
    stage=time.perf_counter(); reason='complete'
    try:
        tick(0)
        if setup_limited: raise Stopped('resource_limit')
        if not total:
            pass  # An empty interval makes the whole shard empty.
        elif algorithm == 'direct':
            for z in product(*ranges): accept(z)
        elif algorithm in ('mitm_hash','mitm_sort'):
            cut=k//2
            def halves(start,end):
                out=[]
                for z in product(*ranges[start:end]):
                    tick(); out.append((sum(signs[i]*table[i][v] for i,v in enumerate(z,start)),z))
                    if len(out)>limits.entries: raise Stopped('resource_limit')
                return out
            t=time.perf_counter(); left=halves(0,cut); right=halves(cut,k); phases['partial_sums']=time.perf_counter()-t
            t=time.perf_counter()
            if algorithm=='mitm_hash':
                index=defaultdict(list)
                for value,z in right: index[value].append(z)
                phases['preprocess']=time.perf_counter()-t
                for value,x in left:
                    tick(0)
                    for y in index.get(e.c-value,[]): accept(x+y)
            else:
                # Sort right with sign reversal so two ascending streams join.
                left.sort(); right=sorted((e.c-value,z) for value,z in right)
                phases['preprocess']=time.perf_counter()-t
                i=j=0
                while i<len(left) and j<len(right):
                    tick(0)
                    if left[i][0]<right[j][0]: i+=1; continue
                    if left[i][0]>right[j][0]: j+=1; continue
                    ii,jj=i+1,j+1; value=left[i][0]
                    while ii<len(left) and left[ii][0]==value: ii+=1
                    while jj<len(right) and right[jj][0]==value: jj+=1
                    for _,x in left[i:ii]:
                        for _,y in right[j:jj]: accept(x+y)
                    i,j=ii,jj
        elif algorithm=='symmetric':
            left_bounds, right_bounds = bounds[:e.p], bounds[e.p:]
            expand = subject.quotient == 'ordered'
            for x in _representatives(left_bounds, expand):
                tick(0)
                for y in _representatives(right_bounds, expand):
                    tick()
                    if expand:
                        for xx in _assignments(x, left_bounds):
                            for yy in _assignments(y, right_bounds):
                                accept(xx+yy)
                    else:
                        accept(x+y)
        else:
            # Suffix sets ignore ordering and predicates: supersets suffice.
            def dfs(z, value):
                nonlocal pruned_leaves
                i=len(z); tick(0)
                for m in moduli:
                    if (e.c-value)%m not in suffix[m][i]:
                        pruning[str(m)]+=1; pruned_leaves += prod(len(r) for r in ranges[i:]); return
                if i==k: accept(z); return
                for v in ranges[i]:
                    tick()
                    if subject.quotient!='ordered' and i not in (0,e.p) and v<z[-1]:
                        pruned_leaves += prod(len(r) for r in ranges[i+1:]); continue
                    dfs(z+(v,),value+signs[i]*table[i][v])
            dfs((),0)
    except Stopped as stop: reason=str(stop)
    except KeyboardInterrupt: reason='user_interrupt'
    phases['search']=max(0.0,time.perf_counter()-stage-phases['partial_sums']-phases['preprocess'])
    stage=time.perf_counter(); ordered=sorted(results)
    heights=[max(map(abs,x+y)) if x+y else None for x,y in ordered]
    minimum=min((h for h in heights if h is not None),default=None)
    complete=reason=='complete'
    record={'schema_version':'3','subject':subject.to_dict(),'bounds':[list(b) for b in bounds],
            'algorithm':algorithm,'mode':mode,'moduli':list(moduli),'limits':asdict(limits),
            'candidate_total':str(total),'work':str(work),'examined':str(examined),
            'classified':str(total) if complete else None,'unprocessed': '0' if complete else None,
            'excluded_without_equation_evaluation':str(total-examined) if complete else None,
            'symmetry_rejected':str(symmetry_rejected),'pruned_subtrees':pruning,'pruned_leaves':str(pruned_leaves),
            'solutions':[[list(map(str,x)),list(map(str,y))] for x,y in ordered],
            'guarantee':{'lower':str(len(results)),'upper':str(len(results)) if complete else None,'infinite':False},
            'complete':complete,'existence':'yes' if results else 'no' if complete else 'unknown',
            'minimum_known_height':None if minimum is None else str(minimum),
            'minimum_proven_in_box':complete,'stop_reason':reason,'arithmetic':arithmetic_bound(subject),
            'phases_seconds':phases,'cpu_seconds':time.process_time()-cpu}
    phases['aggregation']=time.perf_counter()-stage
    record['total_seconds']=time.perf_counter()-started
    return record
