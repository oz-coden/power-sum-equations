#!/usr/bin/env python3
"""Bounded exact data collection; timings are optional, outside normal CI."""
import argparse,csv,gzip,hashlib,itertools,json,math,platform,statistics,subprocess,sys,time,tracemalloc
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from powersum.v2 import Equation,Subject,properties,FILTERS
from powersum.search import solve,ALGORITHMS,arithmetic_bound
from operations.search_runs import digest,atomic_write
from powersum.local_v2 import generate,request_for
from verification.local_v2_checker import check as check_local
from verification.search_checker import check as check_search

SPEC={'version':'3','degrees':list(range(65)),'moduli':list(range(2,33)),
      'reach_degrees':list(range(17))+[31,32,61,64],'reach_moduli':[4,7,8,9,16,25],
      'fiber_degrees':[0,1,2,3,4,6],'fiber_splits':[[1,0],[1,1],[2,0],[2,1],[2,2]],'heights':[1,2,4,6],
      'forward_degrees':[1,2,6,11,12,13,15,17,18,31,32,61,64],'forward_terms':[1,2,4],'forward_bits':[2,4,8,16,32],
      'constant_interval':[-20,20],'benchmark_repeats':3,'warmups':1,'seed':20261209}


def write_dataset(out,name,rows):
    path=out/(name+'.jsonl');path.write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rows))
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
        for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in r.items()})
    raw=path.read_bytes(); csvpath=out/(name+'.csv'); csvbytes=csvpath.read_bytes()
    path.with_suffix('.jsonl.gz').write_bytes(gzip.compress(raw,mtime=0))
    csvpath.with_suffix('.csv.gz').write_bytes(gzip.compress(csvbytes,mtime=0))
    path.unlink();csvpath.unlink()
    return {'id':name,'path':name+'.jsonl.gz','csv':name+'.csv.gz','rows':len(rows),'sha256':hashlib.sha256(raw).hexdigest(),
            'fields':fields,'bytes':len(raw),'compressed_bytes':(out/(name+'.jsonl.gz')).stat().st_size,
            'compression':'gzip; sha256 binds decompressed JSONL bytes'}


def source_hashes():
    names=['experiments/phase3_data.py','powersum/search.py','operations/search_runs.py','powersum/v2.py','powersum/model.py',
           'powersum/local_v2.py','powersum/easy_inverse.py','verification/search_checker.py','verification/local_v2_checker.py','verification/subject_contract.py','datasets/phase-2/map.json']
    return {f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in names}


def collect(out, timings=False):
    out.mkdir(parents=True,exist_ok=True);sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    inputs=source_hashes();input_hash=digest({'specification':SPEC,'sources':inputs});catalog=[]
    def base(name,i,**data):
        return {'record_id':f'{name}-{i:06d}','experiment_id':name,'raw_data_id':f'{name}-{i:06d}',
                'scope':'finite','complete':True,'guarantee_kind':'exact','implementation_sha':sha,'input_hash':input_hash,**data}
    residues=[]
    for n,m in itertools.product(SPEC['degrees'],SPEC['moduli']):
        image=sorted({pow(r,n,m) for r in range(m)})
        residues.append(base('power-residues',len(residues),n=n,modulus=m,residue_count=str(len(image)),residues=image,
                             domain='nonnegative',zero_power='one',generation='complete residue enumeration'))
    catalog.append(write_dataset(out,'power-residues',residues))
    reachable=[]
    for n,m in itertools.product(SPEC['reach_degrees'],SPEC['reach_moduli']):
        image={pow(r,n,m) for r in range(m)}
        for k in range(5):
            for p in range(k+1):
                states={0}
                for i in range(k):states={(a+(1 if i<p else -1)*b)%m for a in states for b in image}
                reachable.append(base('reachable-residues',len(reachable),n=n,p=p,q=k-p,k=k,modulus=m,
                    residue_count=str(len(states)),residues=sorted(states),domain='nonnegative',quotient='ordered',
                    condition_kind='necessary_only',generation='signed residue convolution'))
    catalog.append(write_dataset(out,'reachable-residues',reachable))
    fibers=[];solvability=[];growth=[];hist=[];congruence=[]
    for n,(p,q),H in itertools.product(SPEC['fiber_degrees'],SPEC['fiber_splits'],SPEC['heights']):
        counts=Counter();side=defaultdict(set);storage=defaultdict(set);minimum={};witness={};attrs=defaultdict(Counter)
        for z in itertools.product(range(H+1),repeat=p+q):
            x,y=z[:p],z[p:];c=sum(v**n for v in x)-sum(v**n for v in y);counts[c]+=1
            a,b=tuple(sorted(x)),tuple(sorted(y));side[c].add((a,b));storage[c].add(min((a,b),(b,a)) if p==q and c==0 else (a,b))
            ht=max(z) if z else None
            if c not in minimum or ht<minimum[c]:minimum[c]=ht;witness[c]=[list(map(str,x)),list(map(str,y))]
            prop=properties(Equation(n,p,q,c),x,y)
            for f in FILTERS:
                value=any(z) if f=='nonzero' else prop[f]
                attrs[c][f]+=value is True
        family={'n':n,'p':p,'q':q,'k':p+q,'H':H,'domain':'nonnegative','quotient':'ordered','predicates':[],
                'candidate_total':str((H+1)**(p+q)),'seed':None,'generation':'all tuples in [0,H]^k'}
        for c in sorted(counts):
            subject=Subject(Equation(n,p,q,c),H).to_dict()
            fibers.append(base('constant-fibers',len(fibers),**family,c=str(c),subject=subject,count=str(counts[c]),
                side_count=str(len(side[c])),storage_count=str(len(storage[c])),
                **{f+'_count':str(attrs[c][f]) for f in FILTERS},minimum_height=str(minimum[c]),
                minimum_known_height=str(minimum[c]),minimum_proven_height=str(minimum[c]),
                minimum_scope='global minimum: complete lower height boxes included',witness=witness[c],
                existence='yes',evidence='complete forward fiber enumeration'))
        for c in range(-20,21):
            solvability.append(base('finite-solvability',len(solvability),**family,c=str(c),subject=Subject(Equation(n,p,q,c),H).to_dict(),
                count=str(counts[c]),lower=str(counts[c]),upper=str(counts[c]),existence='yes' if counts[c] else 'no',
                minimum_height=str(minimum[c]) if c in minimum else None,
                evidence='complete finite box; finite absence is not global absence'))
        keys=sorted(counts);gaps=[b-a-1 for a,b in zip(keys,keys[1:])]
        in_window=sum(c in counts for c in range(-20,21));den=41
        growth.append(base('image-growth',len(growth),**family,distinct_constants=str(len(keys)),
            image_min=str(min(keys)),image_max=str(max(keys)),largest_internal_gap=str(max(gaps,default=0)),
            internal_gaps=[[str(a+1),str(b-1),str(b-a-1)] for a,b in zip(keys,keys[1:]) if b>a+1],
            interval_low='-20',interval_high='20',density_numerator=str(in_window),density_denominator=str(den),
            density_approx=in_window/den,mean_fiber_approx=sum(counts.values())/len(counts),
            evidence='finite tuple image; density in the fixed integer interval [-20,20]'))
        for count,num in sorted(Counter(counts.values()).items()):
            hist.append(base('fiber-frequency',len(hist),**family,fiber_size=str(count),constants_with_size=str(num)))
        for m in [4,8,9]:
            for r in range(m):
                congruence.append(base('constant-classes',len(congruence),**family,modulus=m,residue=r,
                    distinct_constants=str(sum(c%m==r for c in counts)),tuple_count=str(sum(v for c,v in counts.items() if c%m==r))))
    for name,rows in [('constant-fibers',fibers),('finite-solvability',solvability),('image-growth',growth),('fiber-frequency',hist),('constant-classes',congruence)]:
        catalog.append(write_dataset(out,name,rows))
    pruning=[];bench=[];runs=[];complexity=[]
    subjects=[Subject(Equation(n,2,1,c),5) for n,c in [(0,1),(1,2),(2,3),(3,1),(4,0),(6,0)]]
    subjects += [Subject(Equation(2,2,2,0),10,'side'),Subject(Equation(3,2,2,0),10,'ordered')]
    for j,s in enumerate(subjects):
        # Old local certificate generation/check costs are kept separate from
        # the solver's coordinate-specific suffix setup.
        t=time.perf_counter();certs=[generate(request_for(s,m)) for m in [7,8,9]];gen=time.perf_counter()-t
        t=time.perf_counter();[check_local(cert,cert['request']) for cert in certs];certcheck=time.perf_counter()-t
        for a in ALGORITHMS:
            r=solve(s,a);check_search(r,s.to_dict(),r['bounds'])
            sid=f'search-{j:03d}-{a}'; runs.append({'record_id':sid,**r})
            pruning.append(base('search-pruning',len(pruning),subject=s.to_dict(),n=s.equation.n,p=s.equation.p,q=s.equation.q,k=s.equation.k,
                c=str(s.equation.c),H=s.height,domain=s.equation.domain,quotient=s.quotient,algorithm=a,candidate_total=r['candidate_total'],
                examined=r['examined'],excluded=r['excluded_without_equation_evaluation'],count=r['guarantee']['lower'],
                raw_result_id=sid,reduction_approx=1-int(r['examined'])/int(r['candidate_total']),pruned_subtrees=r['pruned_subtrees']))
            if timings:
                for _ in range(SPEC['warmups']):solve(s,a)
                for repeat in range(SPEC['benchmark_repeats']):
                    t=time.perf_counter();rep_certs=[generate(request_for(s,m)) for m in [7,8,9]];gen=time.perf_counter()-t
                    t=time.perf_counter();[check_local(cert,cert['request']) for cert in rep_certs];certcheck=time.perf_counter()-t
                    tracemalloc.start();t=time.perf_counter();rr=solve(s,a);searchwall=time.perf_counter()-t
                    _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
                    t=time.perf_counter();verdict=check_search(rr,s.to_dict(),rr['bounds']);checktime=time.perf_counter()-t
                    t=time.perf_counter();payload=json.dumps(rr,sort_keys=True);serial=time.perf_counter()-t
                    t=time.perf_counter();(out/'benchmark-last-result.tmp').write_text(payload);save=time.perf_counter()-t
                    t=time.perf_counter();atomic_write(out/'benchmark-checkpoint.tmp',{'subject':s.to_dict(),'completed':[rr],'implementation_sha':sha,'input_hash':input_hash});checkpoint=time.perf_counter()-t
                    bench.append(base('algorithm-performance',len(bench),subject=s.to_dict(),n=s.equation.n,p=s.equation.p,q=s.equation.q,k=s.equation.k,
                        c=str(s.equation.c),H=s.height,quotient=s.quotient,algorithm=a,repeat=repeat,search_seconds=searchwall,
                        condition_certificate_generation_seconds=gen,condition_certificate_check_seconds=certcheck,
                        independent_replay_seconds=checktime,serialization_seconds=serial,save_seconds=save,
                        checkpoint_seconds=checkpoint,total_seconds=searchwall+checktime+serial+save+gen+certcheck+checkpoint,peak_python_bytes=str(peak),
                        phases_seconds=rr['phases_seconds'],count=rr['guarantee']['lower'],stop_reason=rr['stop_reason'],
                        measurement='warmup=1; tracemalloc search only; wall clock; shared host; no process isolation',raw_result_id=sid))
    for name in ['benchmark-last-result.tmp','benchmark-checkpoint.tmp']:
        if (out/name).exists():(out/name).unlink()
    catalog.append(write_dataset(out,'search-pruning',pruning))
    catalog.append(write_dataset(out,'search-results',runs))
    if timings:catalog.append(write_dataset(out,'algorithm-performance',bench))
    # Matched finite inverse problem and explicit easy single-power control.
    for n in list(range(11,65))+[1,2,3,6]:
        x=(2,3);y=(1,);c=sum(v**n for v in x)-sum(v**n for v in y);s=Subject(Equation(n,2,1,c),4)
        for task,a in [('any_preimage','mitm_hash'),('all_preimages','mitm_hash'),('decision','direct')]:
            mode={'any_preimage':'one','all_preimages':'all','decision':'exists'}[task]
            for rep in range(3 if timings else 1):
                t=time.perf_counter_ns()
                for _ in range(100):outc=sum(v**n for v in x)-sum(v**n for v in y)
                forward=(time.perf_counter_ns()-t)/100/1e9
                r=solve(s,a,mode=mode);check_search(r,s.to_dict(),r['bounds'])
                complexity.append(base('forward-inverse',len(complexity),subject=s.to_dict(),n=n,p=2,q=1,k=3,c=str(c),H=4,
                    domain='nonnegative',quotient='ordered',task=task,algorithm=a,repeat=rep,input_bits=2,output_bits=c.bit_length(),
                    prime_degree=n>=2 and all(n%d for d in range(2,math.isqrt(n)+1)),parity='even' if n%2==0 else 'odd',
                    divisors=[d for d in range(1,n+1) if n%d==0],forward_seconds=forward,inverse_seconds=r['total_seconds'],
                    candidate_total=r['candidate_total'],count_lower=r['guarantee']['lower'],count_upper=r['guarantee']['upper'],
                    complete=r['complete'],stop_reason=r['stop_reason'],success=r['existence']=='yes',
                    input_distribution='fixed (2,3;1), matched across degrees; not an average-case hardness sample',
                    input_tuple=[['2','3'],['1']],original_recovered=any(w==[['2','3'],['1']] for w in r['solutions']),
                    evidence='independent witness/replay check; no lower-bound claim'))
        from powersum.easy_inverse import recover
        # Matched positive-sum high-degree control.
        if n>=4:
            cpos=2**n+3**n+1
            t=time.perf_counter_ns();rooted=recover(cpos,n,3,4);easytime=(time.perf_counter_ns()-t)/1e9
            assert rooted==(1,2,3)
            complexity.append(base('forward-inverse',len(complexity),n=n,p=3,q=0,k=3,c=str(cpos),H=4,domain='nonnegative',quotient='side',task='dominant_positive_sum',algorithm='certified_greedy',repeat=0,input_bits=2,output_bits=cpos.bit_length(),inverse_seconds=easytime,success=True,count_lower='1',count_upper='1',stop_reason='complete',input_distribution='fixed (1,2,3); T307 dominance conditions checked',evidence='T307 + exact reconstructed sum',subject=Subject(Equation(n,3,0,cpos),4,'side').to_dict()))
        # Perfect power can be inverted by exact monotone binary search.
        target=7**n;t=time.perf_counter_ns();lo,hi=0,target+1
        while lo+1<hi:
            mid=(lo+hi)//2
            if mid**n<=target:lo=mid
            else:hi=mid
        elapsed=(time.perf_counter_ns()-t)/1e9;assert lo==7
        complexity.append(base('forward-inverse',len(complexity),n=n,p=1,q=0,k=1,c=str(target),H=7,domain='nonnegative',quotient='ordered',
            task='single_power_preimage',algorithm='integer_binary_root',repeat=0,input_bits=3,output_bits=target.bit_length(),
            inverse_seconds=elapsed,success=True,count_lower='1',count_upper='1',stop_reason='complete',
            input_distribution='fixed base 7; easy control',evidence='exact root verified',subject=Subject(Equation(n,1,0,target),7).to_dict()))
    catalog.append(write_dataset(out,'forward-inverse',complexity))
    forward=[]
    for n,k,b in itertools.product(SPEC['forward_degrees'],SPEC['forward_terms'],SPEC['forward_bits']):
        values=tuple(2**b-1-i for i in range(k));p=(k+1)//2;q=k-p
        for repeat in range(3):
            t=time.perf_counter_ns();cpu=time.process_time_ns()
            for _ in range(100):c=sum(v**n*(1 if i<p else -1) for i,v in enumerate(values))
            cpu_seconds=(time.process_time_ns()-cpu)/100/1e9;elapsed=(time.perf_counter_ns()-t)/100/1e9
            forward.append(base('forward-cost',len(forward),n=n,p=p,q=q,k=k,input_bits=b,output_bits=abs(c).bit_length(),c=str(c),repeat=repeat,forward_seconds=elapsed,cpu_seconds=cpu_seconds,input_tuple=list(map(str,values)),input_distribution='deterministic maximal b-bit bases descending; 100 evaluations per measurement',generation='direct exact forward evaluation; no inverse search',domain='nonnegative',quotient='ordered',evidence='repeated multiplication independently replayed'))
    catalog.append(write_dataset(out,'forward-cost',forward))
    # Import the accepted map without converting unknown/bounds into exact counts.
    maps=[]
    for cell in json.loads((ROOT/'datasets/phase-2/map.json').read_text())['cells']:
        r=cell['record'];e=r['subject']['equation'];g=r['guarantee']
        maps.append(base('accepted-map',len(maps),n=e['n'],p=e['p'],q=e['q'],k=e['p']+e['q'],c=e['c'],
            H=r['subject']['height'],domain=r['subject']['domain'],quotient=r['subject']['quotient'],subject=r['subject'],
            scope='global' if r['subject']['height'] is None else 'finite',complete=None,
            guarantee_kind='infinite' if g['infinite'] else 'exact' if g['lower']==g['upper'] and g['upper'] is not None else 'bounds',
            lower=g['lower'],upper=g['upper'],infinite=g['infinite'],existence=r['existence'],display=r['display'],
            evidence=r,raw_map_cell_id=cell['cell_id']))
    catalog.append(write_dataset(out,'accepted-map',maps))
    metadata={'schema_version':'3','created_at_utc':datetime.now(timezone.utc).isoformat(),'implementation_sha':sha,
              'input_hash':input_hash,'source_hashes':inputs,'specification':SPEC,'timings_included':timings,
              'environment':{'python':platform.python_version(),'platform':platform.platform(),'cpu':platform.processor()},
              'datasets':catalog,'total_rows':sum(x['rows'] for x in catalog),
              'timing_notice':'host dependent, not deterministic; regenerate with --timings',
              'integer_encoding':'c, bases, exact counts and heights are canonical decimal strings; indices/degree/modulus bounded JSON integers',
              'minimum_notice':'finite boxes include all smaller heights; a found minimum is proven for that fixed nonnegative Subject; no result outside its definition',
              'completeness_notice':'dataset rows enumerate explicitly declared finite supports, never infinite-domain absence',
              'seed':SPEC['seed'],'random_sampling_used':False,
              'normalized_record_defaults':{'seed':None,'runtime_seconds':None,'cpu_seconds':None,'maximum_process_memory_bytes':None,'estimated_cost':None,'completed_scope':'the finite support declared in this record/family','stop_reason':'complete','bound_kind':'exact when complete; otherwise lower only','certificate_reference':None,'unmeasured_values':'null means unmeasured/undefined, never numeric zero'},
              'record_resolution':'metadata defaults + dataset entry + row. Search-results carry their full solver records; accepted-map preserves original scope and guarantee.'}
    (out/'manifest.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
    return metadata


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,default=ROOT/'datasets/phase-3');ap.add_argument('--timings',action='store_true');a=ap.parse_args()
    m=collect(a.output,a.timings);print(json.dumps({'status':'PASS','rows':m['total_rows'],'datasets':[(d['id'],d['rows']) for d in m['datasets']]}))
