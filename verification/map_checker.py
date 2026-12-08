"""Independent guards and arithmetic for the narrow initial guarantee catalogue."""
import itertools,json,math,csv
from functools import lru_cache
from pathlib import Path
import jsonschema
from .subject_contract import parse_subject,require,verify_witness,power,FILTERS,number


def canonical(s,x,y):
    if s['quotient']=='ordered':return x,y
    x,y=tuple(sorted(x)),tuple(sorted(y))
    e=s['equation']
    return min((x,y),(y,x)) if s['quotient']=='storage' and e['p']==e['q'] and e['c']=='0' else (x,y)


def direct(s,H):
    n,p,q,c,_=parse_subject(s)
    values=range(1,H+1) if s['domain']=='positive' else range(H+1) if s['domain']=='nonnegative' else range(-H,H+1)
    require(len(values)**(p+q)<=100_000,'Independent map enumeration cap')
    found=set()
    for z in itertools.product(values,repeat=p+q):
        if sum(power(a,n) for a in z[:p])-sum(power(a,n) for a in z[p:])!=c:continue
        witness=[list(map(str,z[:p])),list(map(str,z[p:]))]
        try:x,y=verify_witness(s,witness)
        except ValueError:continue
        found.add(canonical(s,x,y))
    return found


def g(lo=0,hi=None,inf=False,**structure):return {'lower':str(lo),'upper':None if hi is None else str(hi),'infinite':inf,'structure':structure}


def root(a,n):
    # Different root algorithm: exponential bounding followed by bisection.
    lo,hi=0,1
    while power(hi,n)<=a:lo,hi=hi,hi*2
    while hi-lo>1:
        mid=(lo+hi)//2
        if power(mid,n)<=a:lo=mid
        else:hi=mid
    return lo


ROOT=Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def _contracts():
    schema=json.loads((ROOT/'verification/map-record-v2.schema.json').read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    nodes={v['id']:v for v in json.loads((ROOT/'research/references/propositions.json').read_text())['nodes']}
    with (ROOT/'research/references/references.csv').open() as stream:refs={v['reference_id'] for v in csv.DictReader(stream)}
    with (ROOT/'research/references/claims.csv').open() as stream:claims={v['claim_id']:v for v in csv.DictReader(stream)}
    return jsonschema.Draft202012Validator(schema),nodes,refs,claims


def check(record,expected_subject=None):
    """Public complete validation: schema, exact types, references, then semantics.

    An optional external subject binds the result to a caller's intended problem.
    References are checked against the pinned ledgers, not authenticated remotely.
    """
    validator,nodes,refs,claims=_contracts()
    try:validator.validate(record)
    except jsonschema.ValidationError as err:raise ValueError('Map schema: '+err.message) from err
    parse_subject(record['subject'])  # JSON Schema accepts 2.0 as integer; this contract does not.
    if expected_subject is not None:
        parse_subject(expected_subject)
        require(json.dumps(record['subject'],sort_keys=True)==json.dumps(expected_subject,sort_keys=True),'External map subject mismatch')
    explicit_sources={'T214':['R001','R002'],'C003':['R007'],'T221':['R048'],'K201':['R048']}
    for claim in record['claims']:
        rule=claim['proof_id'];source=claim['reference_ids']
        require(rule in nodes,'Unknown proposition/claim ID')
        require(len(source)==len(set(source)) and all(r in refs for r in source),'Unknown or duplicate reference ID')
        if rule!='T218':require(source==explicit_sources.get(rule,[]),'Incorrect rule reference contract')
    require(all(item['proof_id'] in nodes for item in record['necessary_conditions']),'Unknown necessary-condition proof ID')
    literature=record['open_problem']
    if literature is not None:
        require(literature['claim_id'] in claims and literature['claim_id'] in nodes,'Unknown literature claim')
        row=claims[literature['claim_id']]
        require(row['classification']=='Open Problem' and literature['reference_ids']==row['reference_ids'].split(';') and all(r in refs for r in literature['reference_ids']),'Literature source contract')
    result=_check_semantics(record)
    return {**result,'schema_validated':True,'reference_ids_checked':True,
            'external_subject_bound':expected_subject is not None,'provenance_authenticated':False}


def _check_semantics(record):
    """Internal replay. Call check(), which validates its structural preconditions."""
    s=record['subject'];n,p,q,c,H=parse_subject(s);k=p+q;f=s['filters'];pos=s['domain']=='positive';nn=s['domain']=='nonnegative'
    witnesses=set()
    for w in record['witnesses']:
        x,y=verify_witness(s,w);witnesses.add(canonical(s,x,y))
    unrestricted=lambda *allowed:all(not v or key in allowed for key,v in f.items())
    expected_necessary=[]
    if (n,p,q,c)==(6,5,1,0) and (pos or nn):
        if f['primitive']:expected_necessary.append({'condition':'gcd(target,42)=1; one lhs unit per 2/3/7; at least two lhs multiples of 42, including zero','proof_id':'T217'})
        if pos:expected_necessary.append({'condition':'target >= 53','proof_id':'T112'})
    if H is None and n>=1 and k>0 and (not p or not q) and (pos or nn):
        a=c if p else -c
        if a>=0 and (not pos or a>=k):expected_necessary.append({'condition':f'Every base <= {root(a,n)}','proof_id':'T215'})
    if H is None and (pos or nn) and (n,p,q)==(3,3,0) and c%9 in (4,5):expected_necessary.append({'condition':'c mod 9 is not 4 or 5','proof_id':'T212'})
    require(record['necessary_conditions']==expected_necessary,'False necessary-condition metadata')
    verified=[]
    for claim in record['claims']:
        rule=claim['proof_id'];v=claim['guarantee'];expected=None
        if rule=='T201':
            if k==0:
                yes=c==0 and not any(f[t] for t in ['primitive','nonzero'])
                # Empty is trivial; its nontrivial restriction is empty too.
                yes=yes and not f['nontrivial'];expected=g(int(yes),int(yes))
            else:
                require(n==0,'Degree-zero rule')
                if c!=p-q:expected=g(0,0)
                else:
                    require(unrestricted('nonzero'),'Degree-zero predicate scope')
                    if H is None:expected=g(1,None,True)
                    else:
                        size=H if pos else H+1 if nn else 2*H+1
                        # Independently derive the multiset coefficients by recurrence.
                        def coefficient(r):
                            a=1
                            for j in range(1,r+1):a=a*(size+j-1)//j
                            return a
                        if s['quotient']=='ordered':total=size**k
                        else:
                            left,right=coefficient(p),coefficient(q)
                            total=left*right
                            if s['quotient']=='storage' and p==q and c==0:
                                # Burnside: all pairs plus the pairs fixed by side exchange.
                                total=(total+left)//2
                        if total and f['nonzero'] and not pos:total-=1
                        expected=g(total,total)
        elif rule=='T220':
            require(n>=1 and p==q==1 and c==0 and (pos or nn),'Diagonal scope')
            if f['nontrivial'] or f['cancellation_reduced']:expected=g(0,0)
            elif H is None:expected=g(1,1,only_permutation_trivial=True) if f['primitive'] else g(1,None,True,only_permutation_trivial=True)
            else:
                total=int(H>=1) if f['primitive'] else max(0,H-(1 if pos or f['nonzero'] or f['indecomposable'] else 0)+1)
                expected=g(total,total,only_permutation_trivial=True) if total else g(0,0)
        elif rule=='T207':
            require(H is None and n>=1 and c==0 and nn and k>0 and unrestricted('nonzero'),'Homogeneous scope')
            expected=g(1,None,True) if p and q else g(0,0) if f['nonzero'] else g(1,1,only_all_zero=True)
        elif rule=='T202':
            require(H is None and n==1 and k>0 and (pos or nn) and unrestricted('nonzero') and s['quotient']=='ordered','Linear scope')
            if p and q:expected=g(1,None,True)
            else:
                a=c if p else -c
                z=a-k if pos else a
                total=math.comb(z+k-1,k-1) if z>=0 else 0
                if nn and f['nonzero'] and a==0:total=0
                expected=g(total,total)
        elif rule=='T215':
            require(H is None and n>=1 and k>0 and (not p or not q) and (pos or nn),'One-sided scope')
            a=c if p else -c
            if a<0 or pos and a<k:expected=g(0,0)
            elif k==1 and v['upper']==v['lower']:
                r=root(a,n);z=((r,),()) if p else ((),(r,))
                yes=power(r,n)==a
                if yes:
                    try:verify_witness(s,[list(map(str,z[0])),list(map(str,z[1]))])
                    except ValueError:yes=False
                expected=g(int(yes),int(yes))
            else:expected=g(0,(root(a,n)+1)**k)
        elif rule=='T211':
            require(H is None and n==2 and p==q==1 and c and (pos or nn),'Square-difference scope')
            if abs(c)<=1_000_000:
                sols=set();a=abs(c)
                for u in range(1,a+1):
                    if a%u:continue
                    v1=a//u
                    if u>v1 or (u+v1)%2:continue
                    xx,yy=(u+v1)//2,(v1-u)//2
                    xx,yy=(xx,yy) if c>0 else (yy,xx)
                    try:x,y=verify_witness(s,[[str(xx)],[str(yy)]])
                    except ValueError:continue
                    sols.add(canonical(s,x,y))
                expected=g(len(sols),len(sols))
            elif c%4==2:expected=g(0,0)
            else:require(unrestricted('nonzero') and (nn or abs(c) not in [1,4]),'Square construction scope');expected=g(1)
        elif rule=='T212':
            require(H is None,'Global modular rule')
            modulus=9 if (n,p,q)==(3,3,0) else 4 if (n,p,q)==(2,2,0) else 8 if (n,p,q)==(2,3,0) else None
            require(modulus is not None and all((sum(power(a,n) for a in z)-c)%modulus for z in itertools.product(range(modulus),repeat=p)),'No modular obstruction')
            expected=g(0,0)
        elif rule=='T112':
            require((n,p,q,c)==(6,5,1,0) and pos and H is not None and H<53,'Sixth positive height bound');expected=g(0,0)
        elif rule=='T213':
            require(H is None and (n,p,q,c)==(2,2,1,0) and (pos or nn),'Pythagorean family scope');expected=g(1,None,True)
        elif rule=='T214':
            require(H is None and n>2 and p==2 and q==1 and c==0 and (pos or nn) and claim['reference_ids']==['R001','R002'],'FLT scope/source')
            if pos or f['cancellation_reduced'] or f['indecomposable']:expected=g(0,0)
            elif f['primitive']:
                expected=g(2 if s['quotient']=='ordered' else 1,2 if s['quotient']=='ordered' else 1,only_zero_padded_cancellation=True)
            else:expected=g(1,None,True,only_zero_padded_cancellation=True)
        elif rule=='C003':
            require(H is None and (n,p,q,c)==(4,3,1,0) and (pos or nn) and claim['reference_ids']==['R007'],'Elkies scope/source');expected=g(1,None,True)
        elif rule=='T221':
            require(H is None and n==2 and nn and ((p>=4 and q>=1) or (p>=1 and q>=4)) and unrestricted('nonzero') and claim['reference_ids']==['R048'],'Four-square extension scope');expected=g(1,None,True)
        elif rule=='K201':
            require(H is None and n==2 and p>=4 and q==0 and c>=0 and nn and unrestricted('nonzero') and (c!=0 or not f['nonzero']) and claim['reference_ids']==['R048'],'Lagrange scope/source');expected=g(1)
        elif rule=='T206':
            require(H is None and n>=1 and c==0 and not f['primitive'] and any(any((*x,*y)) for x,y in witnesses),'Scaling infinity scope');expected=g(1,None,True)
        elif rule=='T218':
            expected_refs=set()
            if H is None:
                with (Path(__file__).resolve().parents[1]/'datasets/known-solutions.csv').open() as stream:
                    for row in csv.DictReader(stream):
                        if tuple(int(row[t]) for t in ('n','p','q','c'))!=(n,p,q,c):continue
                        w=[json.loads(row[t]) for t in ['x_json','y_json']]
                        try:x,y=verify_witness(s,w)
                        except ValueError:continue
                        if canonical(s,x,y) in witnesses:expected_refs.update(filter(None,row['reference_ids'].split(';')))
            require(claim['reference_ids']==sorted(expected_refs),'Curated witness source mismatch')
            if H is None or v['upper'] is None:expected=g(len(witnesses))
            else:
                sols=direct(s,H);require(sols==witnesses,'Finite map witness coverage');expected=g(len(sols),len(sols))
        else:raise ValueError('Unrecognized mathematical rule')
        require(json.dumps(expected,sort_keys=True)==json.dumps(v,sort_keys=True),'Incorrect guarantee for '+rule)
        verified.append(expected)
    lower=max([int(v['lower']) for v in verified]+[0]);uppers=[int(v['upper']) for v in verified if v['upper'] is not None];upper=min(uppers) if uppers else None
    infinite=any(v['infinite'] for v in verified);structure={}
    for v in verified:
        for key,value in v['structure'].items():
            require(key not in structure or structure[key]==value,'Contradictory structure');structure[key]=value
    require(upper is None or lower<=upper and not infinite,'Contradictory bounds')
    combined=g(lower,upper,infinite,**structure);require(combined==record['guarantee'],'Combined guarantee mismatch')
    existence='yes' if infinite or lower else 'no' if upper==0 else 'unknown'
    require(record['existence']==existence,'Existence display mismatch')
    if record['status'] in ['not_investigated','out_of_scope']:symbol='—'
    elif infinite:symbol='○'
    elif upper==0:symbol='×'
    elif upper==lower:symbol=str(lower)
    elif lower and upper is not None:symbol=f'{lower}↑/{upper}↓'
    elif lower:symbol=f'{lower}↑'
    elif upper is not None:symbol=f'{upper}↓'
    else:symbol='？'
    if symbol not in ['×','—','？'] and (infinite or lower) and structure.get('only_permutation_trivial'):symbol+='＝'
    require(record['display']==symbol,'Map symbol mismatch')
    reason=record['unknown_reason'];literature=record['open_problem']
    if record['status'] in ['not_investigated','out_of_scope']:
        require(existence=='unknown' and not record['claims'] and not record['witnesses'] and reason==record['status'] and literature is None,'Uninvestigated/scope metadata')
    elif existence!='unknown':require(reason is None and literature is None,'Determined set has unknown metadata')
    elif reason=='open_in_cited_literature':
        require((n,p,q,c)==(6,5,1,0) and pos and H is None and s['quotient']=='ordered' and not any(f.values()),'Literature subject scope')
        require(literature=={'claim_id':'C007','reference_ids':['R006','R015','R016']},'Missing literature evidence')
    else:
        require(literature is None,'Literature metadata without matching status')
        if reason=='resource_limit':
            require(H is not None and bool(record['inapplicable_or_limited_methods']),'Resource-limited scope')
        else:require(reason=='method_inconclusive','Unknown inconclusive reason')
    return {'valid':True,'claims_checked':len(verified),'literature_theorems_reproved':False,'formal_verification':False}


if __name__=='__main__':
    import argparse
    from .certificate_checker import load_json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('subject',type=Path);parser.add_argument('record',type=Path)
    args=parser.parse_args()
    print(json.dumps(check(load_json(args.record),load_json(args.subject))))
