#!/usr/bin/env python3
"""Actual Phase 4 sumset, finite-image, boundary and held-out cost experiments."""
import argparse,gzip,hashlib,itertools,json,math,platform,resource,subprocess,sys,time,tracemalloc
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from powersum.residue4 import profile,reach,sumset
from powersum.v2 import Equation,Subject,properties,FILTERS
from powersum.search import solve,ALGORITHMS
from powersum.easy_inverse import recover,root_floor
from verification.search_checker import check as check_search
from verification.local_v2_checker import check as check_local
from powersum.local_v2 import generate as generate_local,request_for
from experiments.phase4_residues import write


def generate(out):
    manifest=json.loads((out/'manifest.json').read_text());spec=json.loads((ROOT/'experiments/phase4_spec.json').read_text());start=time.perf_counter();entries=[];input_hash=manifest['input_hash'];sha=manifest['implementation_sha']
    def row(label,i,**kw):
        return {'record_id':f'P4-{label}-{i:06d}','experiment_id':label,'raw_data_id':f'P4-{label}-{i:06d}','implementation_sha':sha,'input_hash':input_hash,'scope':'finite','complete':True,'guarantee_kind':'exact',**kw}
    def budget():
        if time.perf_counter()-start>180:raise TimeoutError('Research stage time cap')
    signed=[];sat=[]
    for m,M in itertools.product(spec['reach']['degrees'],spec['reach']['moduli']):
        budget();R=set(profile(m,M));table={(0,0):{0}}
        for k in range(spec['reach']['maximum_terms']+1):
            for p in range(k+1):
                q=k-p
                if k:
                    A=table[(p-1,q)] if p else table[(p,q-1)];B=R if p else {(-r)%M for r in R};table[p,q]=sumset(A,B,M)
                S=table[p,q];bound=min(M,1+k*(len(R)-1)) if m>0 and all(M%d for d in range(2,math.isqrt(M)+1)) else None
                signed.append(row('signed-reach',len(signed),n=m,m=m,p=p,q=q,k=k,modulus=M,residues=sorted(S),residue_count=str(len(S)),density_numerator=str(len(S)),density_denominator=str(M),density_approx=len(S)/M,
                    negation_invariant=R=={(-r)%M for r in R},full=len(S)==M,cauchy_davenport_lower=None if bound is None else str(bound),domain='residue_ring',quotient='ordered',proof_ids=['T405','T406','T407'],block='discovery' if M<=32 else 'holdout'))
        if m:
            S={0};steps=0
            while len(S)<M:
                S=sumset(S,R,M);steps+=1
                if steps>M-1:raise AssertionError('0/1 additive basis bound')
            sat.append(row('saturation',len(sat),n=m,m=m,p=steps,q=0,k=steps,modulus=M,minimum_positive_terms=steps,universal_upper=M-1,proof_ids=['T406'],domain='residue_ring',quotient='ordered'))
        else:sat.append(row('saturation',len(sat),n=0,m=0,p=None,q=0,k=None,modulus=M,minimum_positive_terms=None,universal_upper=None,reason='singleton {p-q}; no saturation for M>=2',domain='residue_ring',quotient='ordered'))
    entries.append(write(out,'signed-reach',signed));entries.append(write(out,'saturation',sat))
    images=[];summaries=[];window=[];family_counts={}
    for n,(p,q),H in itertools.product(spec['fibers']['degrees'],spec['fibers']['splits'],spec['fibers']['heights']):
        if (H+1)**(p+q)>spec['resources']['maximum_tuple_candidates_per_family']:raise ValueError('Tuple family cap')
        counts=Counter();minimum={};witness={};sides=defaultdict(set);storage=defaultdict(set);masks=defaultdict(Counter);gcd_counts=Counter()
        for z in itertools.product(range(H+1),repeat=p+q):
            x,y=z[:p],z[p:];c=sum(v**n for v in x)-sum(v**n for v in y);counts[c]+=1
            h=max(z) if z else None
            if c not in minimum or h is not None and h<minimum[c]:minimum[c]=h;witness[c]=[list(map(str,x)),list(map(str,y))]
            a,b=tuple(sorted(x)),tuple(sorted(y));sides[c].add((a,b));storage[c].add(min((a,b),(b,a)) if p==q and c==0 else (a,b))
            prop=properties(Equation(n,p,q,c),x,y);flags=[any(z) if f=='nonzero' else prop[f] for f in FILTERS];mask=sum(1<<i for i,yes in enumerate(flags) if yes is True);masks[c][mask]+=1
            if c==0:gcd_counts[math.gcd(*z) if z else None]+=1
        family_counts[(n,p,q,H)]=counts
        fam={'n':n,'m':n,'p':p,'q':q,'k':p+q,'H':H,'domain':'nonnegative','quotient':'ordered','predicates':[],'candidate_total':str((H+1)**(p+q)),'block':'discovery' if H in [3,5] else 'holdout'}
        for c in sorted(counts):
            images.append(row('constant-images',len(images),**fam,c=str(c),count=str(counts[c]),side_count=str(len(sides[c])),storage_count=str(len(storage[c])),
                minimum_height=None if minimum[c] is None else str(minimum[c]),minimum_proven_height=None if minimum[c] is None else str(minimum[c]),
                flag_mask_counts=[[mask,str(v)] for mask,v in sorted(masks[c].items())],primitive_count=str(sum(v for mask,v in masks[c].items() if mask&2)),cancellation_free_count=str(sum(v for mask,v in masks[c].items() if mask&8)),
                witness=witness[c],subject=Subject(Equation(n,p,q,c),H).to_dict(),existence='yes',proof_ids=['T306','T408']))
        keys=sorted(counts);gaps=[(b-a-1,a+1,b-1) for a,b in zip(keys,keys[1:])];largest=max(gaps,default=(0,None,None));inside=sum(c in counts for c in range(-40,41))
        summaries.append(row('constant-families',len(summaries),**fam,distinct_constants=str(len(counts)),image_min=str(min(keys)),image_max=str(max(keys)),largest_gap=str(largest[0]),largest_gap_interval=[None if v is None else str(v) for v in largest[1:]],
            density_numerator=str(inside),density_denominator='81',density_approx=inside/81,interval_low='-40',interval_high='40',preimage_frequency=[[str(a),str(b)] for a,b in sorted(Counter(counts.values()).items())],
            zero_fiber=str(counts[0]),zero_gcd_distribution=[[None if g is None else str(g),str(v)] for g,v in gcd_counts.items()],proof_ids=['T408']))
        for c in range(-40,41):
            window.append(row('constant-window',len(window),**fam,c=str(c),count=str(counts[c]),existence='yes' if c in counts else 'no_in_box',minimum_height=None if c not in minimum or minimum[c] is None else str(minimum[c]),
                status='finite_exact',global_absence_claimed=False,proof_ids=['T306']))
        if time.perf_counter()-start>180:raise TimeoutError('Research data stage cap')
    # Split large image tables by degree; no prefix is presented as a sample.
    for n in spec['fibers']['degrees']:entries.append(write(out,f'constant-images-m{n}',[r for r in images if r['n']==n]))
    entries.append(write(out,'constant-families',summaries));entries.append(write(out,'constant-window',window))
    boundaries=[]
    for n in spec['boundary']['degrees']:
        budget()
        for p in range(4):
            for q in range(4):
                if p+q>4:continue
                H=spec['boundary']['height'];counts=Counter(sum(v**n*(1 if i<p else -1) for i,v in enumerate(z)) for z in itertools.product(range(H+1),repeat=p+q))
                for c in range(-5,6):
                    obstruction=[M for M in [4,7,8,9,16] if c%M not in reach(n,p,q,M)]
                    guaranteed='yes' if counts[c] else 'no' if obstruction else 'unknown'
                    boundaries.append(row('finite-boundaries',len(boundaries),n=n,m=n,p=p,q=q,k=p+q,c=str(c),H=H,count=str(counts[c]),existence='yes' if counts[c] else 'no_in_box',global_existence=guaranteed,
                        local_obstruction_moduli=obstruction,frontier_in_finite_rectangle=False,domain='nonnegative',quotient='ordered',proof_ids=['T405','T409']))
    for r in boundaries:
        same=[s for s in boundaries if s['n']==r['n'] and s['c']==r['c'] and int(s['count']) and s['p']<=r['p'] and s['q']<=r['q'] and (s['p'],s['q'])!=(r['p'],r['q'])]
        r['frontier_in_finite_rectangle']=bool(int(r['count'])) and not same
    entries.append(write(out,'finite-boundaries',boundaries))
    # New Subject blocks differ from Phase 3's 2/1 and 2/2 benchmark families.
    costs=[];inverse=[]
    for n,(p,q),H in itertools.product(spec['cost']['degrees'],spec['cost']['splits'],spec['cost']['heights']):
        budget();z=tuple(min(H,i+1) for i in range(p+q));c=sum(v**n*(1 if i<p else -1) for i,v in enumerate(z));s=Subject(Equation(n,p,q,c),H)
        certs=[];t=time.perf_counter()
        for M in [4,7,8,9]:certs.append(generate_local(request_for(s,M)))
        condition_generation=time.perf_counter()-t;t=time.perf_counter()
        for cert in certs:check_local(cert,cert['request'])
        condition_check=time.perf_counter()-t
        for a in ['direct','mitm_hash','mitm_sort','modular_dfs']:
            solve(s,a)
            for repeat in range(3):
                tracemalloc.start();t=time.perf_counter();r=solve(s,a);search=time.perf_counter()-t;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
                t=time.perf_counter();check_search(r,s.to_dict(),r['bounds']);verify=time.perf_counter()-t
                t=time.perf_counter();payload=json.dumps(r);serialization=time.perf_counter()-t
                t=time.perf_counter();(out/'cost-probe.tmp').write_text(payload);save=time.perf_counter()-t
                costs.append(row('cost-validation',len(costs),n=n,m=n,p=p,q=q,k=p+q,H=H,c=str(c),subject=s.to_dict(),algorithm=a,repeat=repeat,count=r['guarantee']['lower'],candidate_total=r['candidate_total'],examined=r['examined'],excluded=r['excluded_without_equation_evaluation'],
                    reduction_approx=1-int(r['examined'])/int(r['candidate_total']),search_seconds=search,verification_seconds=verify,serialization_seconds=serialization,save_seconds=save,total_seconds=search+verify+serialization+save+condition_generation+condition_check,condition_generation_seconds=condition_generation,condition_check_seconds=condition_check,local_conditions_applied_by_solver=r['moduli'] if a=='modular_dfs' else [],peak_python_bytes=str(peak),phases_seconds=r['phases_seconds'],block='heldout_subject_splits',scope='finite',domain='nonnegative',quotient='ordered'))
        for task,mode in [('decision','exists'),('any_preimage','one'),('all_preimages','all'),('count','count'),('minimum','minimum')]:
            t=time.perf_counter_ns()
            for _ in range(100):outc=sum(v**n*(1 if i<p else -1) for i,v in enumerate(z))
            forward=(time.perf_counter_ns()-t)/100/1e9;r=solve(s,'mitm_hash',mode=mode);check_search(r,s.to_dict(),r['bounds'])
            inverse.append(row('inverse-validation',len(inverse),n=n,m=n,p=p,q=q,k=p+q,H=H,c=str(c),task=task,algorithm='mitm_hash',input_bits=max(z).bit_length(),output_bits=abs(c).bit_length(),
                forward_seconds=forward,inverse_seconds=r['total_seconds'],count_lower=r['guarantee']['lower'],count_upper=r['guarantee']['upper'],complete=r['complete'],stop_reason=r['stop_reason'],success=r['existence']=='yes',
                guarantee_kind='exact' if r['complete'] else 'lower_bound',result=r,original_recovered=[list(map(str,z[:p])),list(map(str,z[p:]))] in r['solutions'],input_tuple=[list(map(str,z[:p])),list(map(str,z[p:]))],subject=s.to_dict(),domain='nonnegative',quotient='ordered',distribution='fixed maximal ascending/clamped bases; not a hardness sample'))
    if (out/'cost-probe.tmp').exists():(out/'cost-probe.tmp').unlink()
    entries.append(write(out,'cost-validation',costs));entries.append(write(out,'inverse-validation',inverse))
    controls=[]
    for n,H,repeat in itertools.product(spec['cost']['degrees'],spec['cost']['heights'],range(3)):
        z=tuple(min(H,i+1) for i in range(3));c=sum(v**n for v in z);t=time.perf_counter();a=recover(c,n,3,H);greedy=time.perf_counter()-t
        t=time.perf_counter();b=root_floor(H**n,n,H);root=time.perf_counter()-t
        controls.append(row('easy-controls',len(controls),n=n,m=n,p=3,q=0,k=3,H=H,c=str(c),repeat=repeat,domain='nonnegative',quotient='side',
            input_tuple=list(map(str,z)),recovered_multiset=list(map(str,a)),greedy_seconds=greedy,single_power=str(H**n),exact_root=str(b),root_seconds=root,
            dominance=all(t**n>3*(t-1)**n for t in range(1,H+1)),cancellation_constant='0',cancellation_original=[[str(H)],[str(H)]],cancellation_alternative=[['0'],['0']],original_identifiable=False,proof_ids=['T307']))
    entries.append(write(out,'easy-controls',controls))
    budget()
    if sum(f.stat().st_size for f in out.iterdir() if f.is_file())>50_000_000:raise ValueError('Research output cap')
    manifest['datasets'].extend(entries);manifest['total_compressed_data_bytes']=sum((out/e[k]).stat().st_size for e in manifest['datasets']+manifest['image_pools'] for k in ['path','csv']);manifest['total_rows']+=sum(e['rows'] for e in entries);manifest['research_stage']={'wall_seconds':time.perf_counter()-start,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'finite_families':len(summaries),'subjects_for_cost':40,'search_contract_unchanged':'m<=64, k<=8'}
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n');return manifest

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=ROOT/'datasets/phase-4');a=ap.parse_args();r=generate(a.data);print(json.dumps({'datasets':len(r['datasets']),'total_rows':r['total_rows'],'stage':r['research_stage']}))
