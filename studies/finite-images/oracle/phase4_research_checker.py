"""Independent finite data replay. No imports from powersum or producer modules."""
import argparse,csv,gzip,hashlib,io,itertools,json,math,time
from collections import Counter,defaultdict
from pathlib import Path
from .phase4_residue_checker import read,reach_direct
ROOT=Path(__file__).resolve().parents[1]


def power(v,m):
    result=1
    for _ in range(m):result*=v
    return result


def family(m,p,q,H):
    counts=Counter();mins={};sides=defaultdict(set);storage=defaultdict(set);flags=defaultdict(Counter);gcds=Counter()
    for z in itertools.product(range(H+1),repeat=p+q):
        terms=[power(a,m)*(1 if i<p else -1) for i,a in enumerate(z)];c=sum(terms);x,y=z[:p],z[p:];counts[c]+=1
        h=max(z,default=None)
        if c not in mins or h is not None and h<mins[c]:mins[c]=h
        a,b=tuple(sorted(x)),tuple(sorted(y));sides[c].add((a,b));storage[c].add(min((a,b),(b,a)) if p==q and c==0 else (a,b))
        attrs=[bool(any(z)),bool(z) and math.gcd(*z)==1,not(c==0 and Counter(x)==Counter(y)),not(set(x)&set(y)),
               not any(sum(v for i,v in enumerate(terms) if mask>>i&1)==0 for mask in range(1,2**len(z)-1))]
        flags[c][sum(1<<i for i,yes in enumerate(attrs) if yes)]+=1
        if c==0:gcds[math.gcd(*z) if z else None]+=1
    return counts,mins,sides,storage,flags,gcds


def verify(out):
    start=time.perf_counter();manifest=json.loads((out/'manifest.json').read_text());spec=json.loads((ROOT/'experiments/phase4_spec.json').read_text());tables={};total=0
    for e in manifest['datasets']:
        rows=read(e,out);total+=len(rows)
        if not e['id'].startswith('power-images-'):tables[e['id']]=rows
        # Compare every CSV cell against the exact JSONL value, including nested decimal strings.
        csvrows=list(csv.DictReader(io.StringIO(gzip.decompress((out/e['csv']).read_bytes()).decode())))
        if len(csvrows)!=len(rows):raise ValueError('CSV row cardinality')
        for r,csvr in zip(rows,csvrows):
            if not set(r)<=set(e['fields']):raise ValueError('Missing/extra row field')
            for k,v in r.items():
                expected=json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else '' if v is None else str(v)
                if isinstance(v,(dict,list)):
                    if json.loads(csvr[k])!=v:raise ValueError('CSV nested precision mismatch')
                elif csvr[k]!=expected:raise ValueError('CSV precision/serialization mismatch')
            if r['input_hash']!=manifest['input_hash'] or r['implementation_sha']!=manifest['implementation_sha']:raise ValueError('Row provenance')
    if total!=manifest['total_rows']:raise ValueError('Manifest total')
    cache={}
    for r in tables['signed-reach']:
        key=(r['m'],r['p'],r['q'],r['modulus']);expected=reach_direct(*key);cache[key]=expected
        if r['residues']!=sorted(expected) or r['residue_count']!=str(len(expected)) or r['full']!=(len(expected)==r['modulus']):raise ValueError('Signed image')
        if r['density_numerator']!=str(len(expected)) or r['density_denominator']!=str(r['modulus']) or r['density_approx']!=len(expected)/r['modulus']:raise ValueError('Signed density')
        if r['cauchy_davenport_lower'] is not None and len(expected)<int(r['cauchy_davenport_lower']):raise ValueError('Prime lower bound')
    for r in tables['saturation']:
        m,M=r['m'],r['modulus']
        if not m:
            if r['minimum_positive_terms'] is not None:raise ValueError('Zero degree saturation')
            continue
        R={pow(a,m,M) for a in range(M)};S={0};k=0
        while len(S)<M:S={(a+b)%M for a in S for b in R};k+=1
        if r['minimum_positive_terms']!=k or k>M-1:raise ValueError('Saturation threshold')
    families={}
    for m,(p,q),H in itertools.product(spec['fibers']['degrees'],spec['fibers']['splits'],spec['fibers']['heights']):families[m,p,q,H]=family(m,p,q,H)
    image_rows=sum((tables['constant-images-m'+str(m)] for m in spec['fibers']['degrees']),[]);seen=defaultdict(set)
    for r in image_rows:
        key=(r['m'],r['p'],r['q'],r['H']);c=int(r['c']);counts,mins,sides,storage,flags,gcds=families[key];seen[key].add(c)
        if (r['count'],r['side_count'],r['storage_count'])!=(str(counts[c]),str(len(sides[c])),str(len(storage[c]))):raise ValueError('Fiber/quotient count')
        if r['flag_mask_counts']!=[[k,str(v)] for k,v in sorted(flags[c].items())]:raise ValueError('Overlapping predicate partition')
        if r['primitive_count']!=str(sum(v for mask,v in flags[c].items() if mask&2)) or r['cancellation_free_count']!=str(sum(v for mask,v in flags[c].items() if mask&8)):raise ValueError('Filtered count')
        minimum=None if mins[c] is None else str(mins[c])
        if r['minimum_height']!=minimum or r['minimum_proven_height']!=minimum:raise ValueError('Proven box minimum')
        x,y=([int(v) for v in side] for side in r['witness'])
        if len(x)!=r['p'] or len(y)!=r['q'] or any(not 0<=a<=r['H'] for a in x+y) or sum(power(a,r['m']) for a in x)-sum(power(a,r['m']) for a in y)!=c:raise ValueError('Minimum witness')
        if (max(x+y) if x+y else None)!=mins[c]:raise ValueError('Witness minimum')
    if any(seen[k]!=set(families[k][0]) for k in families):raise ValueError('Missing image constant')
    for r in tables['constant-window']:
        counts,mins,*_=families[r['m'],r['p'],r['q'],r['H']];c=int(r['c'])
        if r['count']!=str(counts[c]) or r['existence']!=('yes' if counts[c] else 'no_in_box') or r['global_absence_claimed'] is not False:raise ValueError('Finite/global confusion')
    for r in tables['constant-families']:
        counts,mins,sides,storage,flags,gcds=families[r['m'],r['p'],r['q'],r['H']];keys=sorted(counts);gap=max([(b-a-1,a+1,b-1) for a,b in zip(keys,keys[1:])],default=(0,None,None))
        if r['distinct_constants']!=str(len(keys)) or r['largest_gap']!=str(gap[0]) or r['preimage_frequency']!=[[str(a),str(b)] for a,b in sorted(Counter(counts.values()).items())]:raise ValueError('Image summary')
        if r['density_numerator']!=str(sum(c in counts for c in range(-40,41))) or r['density_denominator']!='81':raise ValueError('Fixed interval density')
        # Check the gcd stratification as a disjoint partition and T408's primitive reconstruction.
        if r['zero_fiber']!=str(counts[0]) or {None if g is None else int(g):int(v) for g,v in r['zero_gcd_distribution']}!=dict(gcds):raise ValueError('Gcd strata')
        if r['k']:
            primitive={h:family(r['m'],r['p'],r['q'],h)[4][0] for h in set(r['H']//d for d in range(1,r['H']+1))}
            expected=1+sum(sum(v for mask,v in primitive[r['H']//d].items() if mask&2) for d in range(1,r['H']+1))
            if counts[0]!=expected:raise ValueError('T408 primitive reconstruction')
    boundaries={}
    for r in tables['finite-boundaries']:
        key=(r['m'],r['p'],r['q'],r['H'])
        if key not in boundaries:boundaries[key]=family(*key)[0]
        c=int(r['c']);N=boundaries[key][c];obs=[M for M in [4,7,8,9,16] if c%M not in reach_direct(r['m'],r['p'],r['q'],M)]
        if r['count']!=str(N) or r['local_obstruction_moduli']!=obs or r['global_existence']!=('yes' if N else 'no' if obs else 'unknown'):raise ValueError('Boundary guarantee')
        smaller=any(s['m']==r['m'] and s['c']==r['c'] and int(s['count']) and s['p']<=r['p'] and s['q']<=r['q'] and (s['p'],s['q'])!=(r['p'],r['q']) for s in tables['finite-boundaries'])
        if r['frontier_in_finite_rectangle']!=(bool(N) and not smaller):raise ValueError('Finite frontier')
    from .search_checker import check as replay,enumerate_set
    cost_cache={}
    for r in tables['cost-validation']:
        key=json.dumps(r['subject'],sort_keys=True);H=r['H'];bounds=[[0,H]]*r['k']
        if key not in cost_cache:cost_cache[key]=len(enumerate_set(r['subject'],bounds))
        if r['count']!=str(cost_cache[key]) or int(r['examined'])+int(r['excluded'])!=int(r['candidate_total']):raise ValueError('Cost result/accounting')
        names=['search_seconds','verification_seconds','serialization_seconds','save_seconds','condition_generation_seconds','condition_check_seconds']
        if any(type(r[k]) not in (int,float) or not math.isfinite(r[k]) or r[k]<0 for k in names) or not math.isclose(r['total_seconds'],sum(r[k] for k in names),rel_tol=1e-12):raise ValueError('Total cost partition')
    for r in tables['inverse-validation']:
        replay(r['result'],r['subject'],r['result']['bounds'])
        if r['count_lower']!=r['result']['guarantee']['lower'] or r['count_upper']!=r['result']['guarantee']['upper'] or r['complete']!=r['result']['complete']:raise ValueError('Inverse task guarantee')
    for r in tables['easy-controls']:
        n,H=r['m'],r['H'];z=list(map(int,r['input_tuple']));a=list(map(int,r['recovered_multiset']))
        if sorted(z)!=a or sum(power(v,n) for v in a)!=int(r['c']) or not all(power(t,n)>3*power(t-1,n) for t in range(1,H+1)):raise ValueError('Dominance control')
        b=int(r['exact_root'])
        if power(b,n)!=int(r['single_power']) or b!=H or r['original_identifiable'] is not False or H<=0:raise ValueError('Root/cancellation control')
    if time.perf_counter()-start>180:raise TimeoutError('Independent research verification cap')
    return {'status':'PASS','rows':total,'signed_conditions':len(tables['signed-reach']),'finite_families':len(families),'constant_image_rows':len(image_rows),'boundary_cells':len(tables['finite-boundaries']),'cost_repeats':len(tables['cost-validation']),'inverse_tasks':len(tables['inverse-validation']),'wall_seconds':time.perf_counter()-start,'independence':'no powersum/producer imports; repeated multiplication, tuple replay, independent predicates; deterministic blocks not statistical independence'}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=ROOT/'datasets/phase-4');a=ap.parse_args();print(json.dumps(verify(a.data)))
