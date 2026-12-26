"""Small theorem-driven queries. General rules are retained, not expanded as truth tables."""
from dataclasses import replace
import csv,json,math
from pathlib import Path
from .v2 import Equation,Subject,FILTERS,count,nth_root,reference_solutions,integer


def _ledger_path():
    """The wheel, lab projection and source checkout share one versioned CSV."""
    package = Path(__file__).resolve().parent
    if (package / "ledger").is_dir():
        return package / "ledger" / "known-solutions.csv"
    if package.parent.name == "src" and (package.parent.parent / "pyproject.toml").is_file():
        return package.parent.parent / "studies/definitions/data/known-solutions.csv"
    return package.parent / "datasets/known-solutions.csv"


def degree_zero_count(subject):
    """T201: finite all/nonzero cardinality under the requested quotient.

    Multisets count same-side orbits. When storage also exchanges equal sides,
    its representatives are unordered pairs of multisets, with repetition.
    """
    e=subject.equation;H=subject.height
    if e.n!=0 or H is None or any(getattr(subject,k) for k in FILTERS if k!='nonzero'):
        raise ValueError('Degree-zero count scope')
    if e.c!=e.p-e.q:return 0
    size=H if e.domain=='positive' else H+1 if e.domain=='nonnegative' else 2*H+1
    def multisets(r):
        return 1 if r==0 else math.comb(size+r-1,r) if size else 0
    if subject.quotient=='ordered':total=size**e.k
    elif subject.quotient=='storage' and e.p==e.q and e.c==0:
        a=multisets(e.p);total=a*(a+1)//2
    else:total=multisets(e.p)*multisets(e.q)
    # Removing the all-zero tuple removes exactly one orbit, including the empty tuple.
    if subject.nonzero and total and (e.domain!='positive' or e.k==0):total-=1
    return total


def guarantee(lower=0,upper=None,infinite=False,**structure):
    return {'lower':str(lower),'upper':None if upper is None else str(upper),'infinite':infinite,'structure':structure}


def merge_guarantees(items):
    lo=0;hi=None;infinite=False;structure={}
    for item in items:
        if type(item) is not dict or set(item)!={'lower','upper','infinite','structure'}:raise ValueError('Guarantee fields')
        from .v2 import decimal
        a=decimal(item['lower']);b=None if item['upper'] is None else decimal(item['upper'])
        if a<0 or b is not None and b<0 or type(item['infinite']) is not bool:raise ValueError('Guarantee values')
        if type(item['structure']) is not dict or any(k not in ['only_all_zero','only_permutation_trivial','only_zero_padded_cancellation'] or type(v) is not bool for k,v in item['structure'].items()):raise ValueError('Structure attributes')
        for k,v in item['structure'].items():
            if k in structure and structure[k]!=v:raise ValueError('Contradictory structure guarantees')
            structure[k]=v
        lo=max(lo,a);hi=b if hi is None else hi if b is None else min(hi,b);infinite|=item['infinite']
    if hi is not None and (lo>hi or infinite):raise ValueError('Contradictory cardinality guarantees')
    return guarantee(lo,hi,infinite,**structure)


def display(g,status='investigated'):
    if status in ['not_investigated','out_of_scope']:return '—'
    lo=int(g['lower']);hi=None if g['upper'] is None else int(g['upper'])
    if g['infinite']:out='○'
    elif hi==0:return '×'
    elif hi is not None and hi==lo:out=str(lo)
    elif lo>0 and hi is not None:out=f'{lo}↑/{hi}↓'
    elif lo>0:out=f'{lo}↑'
    elif hi is not None:out=f'{hi}↓'
    else:out='？'
    if (g['infinite'] or lo>0) and g['structure'].get('only_permutation_trivial'):out+='＝'
    return out


def square_difference(c,domain):
    """Complete factor-pair construction for nonzero c, explicitly capped."""
    if not c or abs(c)>1_000_000:raise ValueError('Small factor enumeration cap')
    a=abs(c);out=set()
    for d in range(1,math.isqrt(a)+1):
        if a%d:continue
        b=a//d
        if (d+b)%2:continue
        x,y=(d+b)//2,(b-d)//2
        if domain=='positive' and not y:continue
        out.add(((x,),(y,)) if c>0 else ((y,),(x,)))
    return out


def query(subject,finite_cap=100_000):
    if type(subject) is not Subject:raise ValueError('Typed subject required')
    integer(finite_cap,'finite cap',0)
    if subject.equation.n>64 or subject.equation.k>8:raise ValueError('Map prototype reference cap n<=64, k<=8')
    e=subject.equation;n,p,q,c=e.n,e.p,e.q,e.c;f={k:getattr(subject,k) for k in FILTERS}
    claims=[];witnesses={};necessary=[];failed=[];witness_refs=set()
    def add(rule,g,refs=(),construction=None):
        claims.append({'proof_id':rule,'reference_ids':list(refs),'guarantee':g,'construction':construction})
    def exact(rule,solutions,refs=(),**structure):
        values={subject.key(*z) for z in solutions if subject.contains(*z)}
        add(rule,guarantee(len(values),len(values),**structure),refs)
        for x,y in solutions:
            if subject.contains(x,y):witnesses[subject.key(x,y)]=[list(map(str,x)),list(map(str,y))]
    def unfiltered(*allowed):return all(not need or k in allowed for k,need in f.items())
    positive=e.domain=='positive';nn=e.domain=='nonnegative'
    if e.domain=='integer' and subject.height is None:
        return _result(subject,[],{},[],['Global signed-domain rules are outside this prototype'],'out_of_scope')
    if e.k==0 and subject.height is not None:
        exact('T201',[((),())] if c==0 else [])
        if witnesses:add('T218',guarantee(len(witnesses)))
        return _result(subject,claims,witnesses,necessary,failed)
    # Unit rays give primitive nonnegative witnesses, but do not prove primitive infinitude.
    if n>=1 and nn and c==0 and p and q:
        for i in range(p):
            for j in range(q):
                x=tuple(int(a==i) for a in range(p));y=tuple(int(a==j) for a in range(q))
                if subject.contains(x,y):witnesses[subject.key(x,y)]=[list(map(str,x)),list(map(str,y))]
    if n==6 and p==5 and q==1 and c==0 and (positive or nn):
        if subject.primitive:
            necessary.append({'condition':'gcd(target,42)=1; one lhs unit per 2/3/7; at least two lhs multiples of 42, including zero','proof_id':'T217'})
        if positive:
            necessary.append({'condition':'target >= 53','proof_id':'T112'})
            if subject.height is not None and subject.height<53:add('T112',guarantee(0,0))
    if subject.height is not None:
        values=(subject.height if positive else subject.height+1 if nn else 2*subject.height+1)
        if values**e.k<=finite_cap:
            exact('T218',reference_solutions(e,subject.height,candidate_cap=finite_cap))
        else:failed.append('Finite Cartesian cap exceeded; no completeness conclusion from this method')
        if n==0 and (unfiltered('nonzero') or c!=p-q):
            total=degree_zero_count(subject) if c==p-q else 0
            add('T201',guarantee(total,total))
        if witnesses:add('T218',guarantee(len(witnesses)))
        # A nonzero-degree diagonal also has a symbolic finite count.
        if n>=1 and p==q==1 and c==0 and (positive or nn):
            low=1 if positive or subject.nonzero or subject.primitive or subject.indecomposable else 0
            total=max(0,subject.height-low+1)
            if subject.primitive:total=int(subject.height>=1)
            if subject.nontrivial or subject.cancellation_reduced:total=0
            add('T220',guarantee(total,total,only_permutation_trivial=True) if total else guarantee(0,0))
        return _result(subject,claims,witnesses,necessary,failed)
    if e.k==0:
        exact('T201',[((),())] if c==0 else [])
    elif n==0:
        if c!=p-q:add('T201',guarantee(0,0))
        elif unfiltered('nonzero'):
            add('T201',guarantee(1,None,True),construction='Vary one base; all zeroth powers are one')
    elif positive or nn:
        if p==q==1 and c==0:
            if subject.nontrivial or subject.cancellation_reduced:add('T220',guarantee(0,0))
            elif subject.primitive:exact('T220',[((1,),(1,))],only_permutation_trivial=True)
            else:add('T220',guarantee(1,None,True,only_permutation_trivial=True),construction='(t,t), t>=1')
        if c==0 and nn and unfiltered('nonzero'):
            if p and q:add('T207',guarantee(1,None,True),construction='(t,0,...;t,0,...), t>=1')
            elif subject.nonzero:add('T207',guarantee(0,0))
            else:add('T207',guarantee(1,1,only_all_zero=True))
        if n==1 and unfiltered('nonzero') and subject.quotient=='ordered':
            if p and q:add('T202',guarantee(1,None,True),construction='Solve x1-y1 after fixing the remaining bases')
            else:
                k=p+q;a=c if p else -c
                base=1 if positive else 0
                total=math.comb(a-base*k+k-1,k-1) if k and a>=base*k else 0
                if nn and subject.nonzero and a==0:total=0
                add('T202',guarantee(total,total))
        if q==0 or p==0:
            k=p+q;a=c if p else -c
            if k:
                if a<0 or positive and a<k:add('T215',guarantee(0,0))
                else:
                    bound=nth_root(max(a,0),n)
                    add('T215',guarantee(0,(bound+1)**k))
                    necessary.append({'condition':f'Every base <= {bound}','proof_id':'T215'})
                    if k==1:
                        r=nth_root(max(a,0),n)
                        sols=[((r,),()) if p else ((),(r,))] if a>=0 and r**n==a else []
                        exact('T215',sols)
        if n==2 and p==q==1 and c:
            if abs(c)<=1_000_000:exact('T211',square_difference(c,e.domain))
            elif c%4==2:add('T211',guarantee(0,0))
            elif unfiltered('nonzero') and (nn or abs(c) not in (1,4)):
                add('T211',guarantee(1),construction='Odd c: ((c+1)/2,(c-1)/2); c=4a: (a+1,a-1), then side exchange')
        if n==3 and p==3 and q==0 and c%9 in (4,5):
            add('T212',guarantee(0,0));necessary.append({'condition':'c mod 9 is not 4 or 5','proof_id':'T212'})
        if n==2 and p==2 and q==0 and c%4==3:add('T212',guarantee(0,0))
        if n==2 and p==3 and q==0 and c%8==7:add('T212',guarantee(0,0))
        if n==2 and p==2 and q==1 and c==0:
            add('T213',guarantee(1,None,True),construction='(2t+1,2t(t+1);2t^2+2t+1), t>=1')
        if n>2 and p==2 and q==1 and c==0:
            if positive or subject.cancellation_reduced or subject.indecomposable:
                add('T214',guarantee(0,0),['R001','R002'])
            elif nn:
                if subject.primitive:exact('T214',[((1,0),(1,)),((0,1),(1,))],['R001','R002'],only_zero_padded_cancellation=True)
                else:add('T214',guarantee(1,None,True,only_zero_padded_cancellation=True),['R001','R002'],construction='The two zero-padded rays; all-zero point counted once')
        if n==4 and p==3 and q==1 and c==0:
            add('C003',guarantee(1,None,True),['R007'],construction='Known infinite primitive positive family; embeds into the nonnegative domain')
        if n==2 and nn and ((p>=4 and q>=1) or (p>=1 and q>=4)) and unfiltered('nonzero'):
            add('T221',guarantee(1,None,True),['R048'],construction='Represent t^2+c by four squares for arbitrarily large t, then zero pad or exchange')
        if n==2 and p>=4 and q==0 and c>=0 and nn and unfiltered('nonzero'):
            if c or not subject.nonzero:add('K201',guarantee(1),['R048'],construction='Lagrange four-square theorem followed by zero padding')
    # Curated witnesses provide existence; they never prove primitive infinitude by scaling.
    with _ledger_path().open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if tuple(int(row[k]) for k in ('n','p','q','c'))!=(n,p,q,c):continue
            x,y=[tuple(map(int,json.loads(row[k]))) for k in ('x_json','y_json')]
            if subject.contains(x,y):
                witnesses[subject.key(x,y)]=[list(map(str,x)),list(map(str,y))]
                witness_refs.update(filter(None,row['reference_ids'].split(';')))
    if witnesses:
        add('T218',guarantee(len(witnesses)),sorted(witness_refs),construction='Distinct exact witnesses under the requested quotient; curated provenance in datasets/known-solutions.csv')
        if n>=1 and c==0 and not subject.primitive and any(any(int(a) for side in w for a in side) for w in witnesses.values()):
            add('T206',guarantee(1,None,True),construction='Positive integer multiples of a nonzero witness')
    return _result(subject,claims,witnesses,necessary,failed)


def _result(subject,claims,witnesses,necessary,failed,status='investigated'):
    g=merge_guarantees([x['guarantee'] for x in claims]);exist='yes' if g['infinite'] or int(g['lower'])>0 else 'no' if g['upper']=='0' else 'unknown'
    reason=None
    open_problem=None
    if exist=='unknown':
        e=subject.equation
        if status=='not_investigated':reason='not_investigated'
        elif status=='out_of_scope':reason='out_of_scope'
        elif subject.height is not None and failed:reason='resource_limit'
        elif (e.n,e.p,e.q,e.c,e.domain)==(6,5,1,0,'positive') and subject.height is None and subject.quotient=='ordered' and not any(getattr(subject,k) for k in FILTERS):
            reason='open_in_cited_literature'
            open_problem={'claim_id':'C007','reference_ids':['R006','R015','R016']}
        else:reason='method_inconclusive'
    return {'subject':subject.to_dict(),'status':status,'existence':exist,'guarantee':g,'display':display(g,status),
            'unknown_reason':reason,'open_problem':open_problem,'claims':claims,'necessary_conditions':necessary,'witnesses':sorted(witnesses.values()),
            'inapplicable_or_limited_methods':failed,'novelty':'standard_rederivation_or_known_specialization',
            'verification':'written proofs plus finite implementation checks; not an independent audit'}


def invalidate_dependents(nodes,invalid):
    ids={v['id'] for v in nodes}
    if len(ids)!=len(nodes) or any(dep not in ids for v in nodes for dep in v['dependencies']):raise ValueError('Dependency identities')
    visited=set();active=set()
    def visit(key):
        if key in active:raise ValueError('Cyclic proof dependency')
        if key in visited:return
        active.add(key)
        for dep in next(v for v in nodes if v['id']==key)['dependencies']:visit(dep)
        active.remove(key);visited.add(key)
    for key in ids:visit(key)
    bad=set(invalid)
    if not bad<=ids:raise ValueError('Unknown invalidated proposition')
    while True:
        updated=bad|{v['id'] for v in nodes if set(v['dependencies'])&bad}
        if updated==bad:return sorted(bad)
        bad=updated
