#!/usr/bin/env python3
"""Bounded residue-ring census; exact image pools and compact summary shards."""
import argparse,csv,gzip,hashlib,io,json,math,platform,resource,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from powersum.residue4 import profile,count_formula,factors,periodic_contract


def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()


def sources():
    return {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['powersum/residue4.py','experiments/phase4_residues.py','experiments/phase4_research.py','experiments/phase4_spec.json','powersum/v2.py','powersum/model.py','powersum/search.py','powersum/easy_inverse.py','powersum/local_v2.py','verification/search_checker.py','verification/subject_contract.py','verification/local_v2_checker.py']}


def write(out,name,rows):
    raw=b''.join(canonical(r)+b'\n' for r in rows);data=gzip.compress(raw,mtime=0);(out/(name+'.jsonl.gz')).write_bytes(data)
    fields=list(dict.fromkeys(k for r in rows for k in r));buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=fields,lineterminator='\n');w.writeheader()
    for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(list,dict)) else v for k,v in r.items()})
    (out/(name+'.csv.gz')).write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))
    return {'id':name,'path':name+'.jsonl.gz','csv':name+'.csv.gz','fields':fields,'rows':len(rows),'bytes':len(raw),'compressed_bytes':len(data),'sha256':hashlib.sha256(raw).hexdigest(),'compression':'gzip; sha256 binds decompressed JSONL bytes'}


def generate(out,max_m=100,max_modulus=1000,seconds=180):
    if type(max_m) is not int or type(max_modulus) is not int or not 0<=max_m<=200 or not 2<=max_modulus<=10000:raise ValueError('Census contract')
    total=(max_m+1)*(max_modulus-1)
    if total>110000 or not 0<seconds<=180:raise ValueError('Census resource limits')
    out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();cpu=time.process_time();source=sources();sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    spec={'version':'4','maximum_m':max_m,'maximum_modulus':max_modulus,'required_initial_conditions':33215,'scope':'complete residue rings, not bounded bases or global integer solutions'}
    input_hash=hashlib.sha256(canonical({'specification':spec,'sources':source})).hexdigest();entries=[];pool_entries=[];done=0;unique=0;rows=[];pools=[]
    block=0;counts={};mismatch=0
    for M in range(2,max_modulus+1):
        if time.perf_counter()-start>seconds:raise TimeoutError('No completion manifest: bounded census stopped')
        fs=factors(M);kind='prime' if len(fs)==1 and fs[0][1]==1 else 'prime_power' if len(fs)==1 else 'composite_mixed'
        lam_start,lam=periodic_contract(M);phi=math.prod((p-1)*p**(a-1) for p,a in fs);seen={}
        for m in range(max_m+1):
            f=profile(m,M);expected=count_formula(m,M);assert expected==len(f)
            key=tuple(f.items())
            if key not in seen:
                pid=f'PI-{M}-{len(seen)}';seen[key]=pid;unique+=1
                pools.append({'record_id':pid,'modulus':M,'residues':list(f),'fibers':[[r,str(v)] for r,v in f.items()],
                    'implementation_sha':sha,'input_hash':input_hash})
            pid=seen[key];unit_image=sum(math.gcd(r,M)==1 for r in f);sizes=list(f.values())
            prime_prediction=1+(M-1)//math.gcd(m,M-1) if kind=='prime' and m>0 else None
            row={'record_id':f'P4R-{M}-{m}','experiment_id':'power-image-census','raw_data_id':pid,'m':m,'n':m,'modulus':M,'modulus_kind':kind,'factorization':[[p,a] for p,a in fs],
                 'residue_count':str(len(f)),'theory_count':str(expected),'difference':'0','density_numerator':str(len(f)),'density_denominator':str(M),'density_approx':len(f)/M,
                 'unit_image_count':str(unit_image),'nonunit_image_count':str(len(f)-unit_image),'unit_input_count':str(phi),'nonunit_input_count':str(M-phi),
                 'zero_fiber':str(f.get(0,0)),'fiber_min':str(min(sizes)),'fiber_max':str(max(sizes)),'fiber_sizes':sorted(set(sizes)),
                 'prime_gcd':None if kind!='prime' or m==0 else math.gcd(m,M-1),'prime_prediction':None if prime_prediction is None else str(prime_prediction),
                 'eventual_start':lam_start,'function_period':lam,'parity':'zero' if m==0 else 'even' if m%2==0 else 'odd',
                 'prime_degree':m>=2 and len(factors(m))==1 and factors(m)[0][1]==1,'domain':'residue_ring','quotient':'ordered','scope':'finite_residue_ring','complete':True,
                 'guarantee_kind':'exact','block':'discovery' if M<=512 else 'holdout','image_id':pid,'proof_ids':['T401','T402','T403'] if m else ['T401'],
                 'implementation_sha':sha,'input_hash':input_hash}
            rows.append(row);done+=1
        if M%64==1 or M==max_modulus:
            entry=write(out,f'power-images-{block:02d}',rows);pool=write(out,f'power-image-pool-{block:02d}',pools);entry['image_pool']=pool;entries.append(entry);pool_entries.append(pool);rows=[];pools=[];block+=1
            if sum(p.stat().st_size for p in out.iterdir() if p.is_file())>50_000_000:raise ValueError('Output size cap')
    report={'schema_version':'4','specification':spec,'implementation_sha':sha,'source_hashes':source,'input_hash':input_hash,'normalized_record_defaults':{},
            'record_resolution':'explicit Phase 4 row provenance; image pools independently hashed','datasets':entries,'image_pools':pool_entries,'total_rows':done,'unique_profiles':unique,
            'initial_grid_conditions':sum(1 for M in range(2,min(512,max_modulus)+1) for m in range(min(64,max_m)+1)),
            'positive_degree_conditions':max_m*(max_modulus-1),'complete':True,'stop_reason':'complete','wall_seconds':time.perf_counter()-start,'cpu_seconds':time.process_time()-cpu,
            'maximum_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'environment':{'python':platform.python_version(),'platform':platform.platform()},
            'output_bytes':sum((out/e[k]).stat().st_size for e in entries+pool_entries for k in ['path','csv']),'seed':20261210,'sampling':'exhaustive; formula-related blocks are not statistically independent'}
    (out/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');return report

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=ROOT/'datasets/phase-4');ap.add_argument('--max-m',type=int,default=100);ap.add_argument('--max-modulus',type=int,default=1000);a=ap.parse_args()
    r=generate(a.output,a.max_m,a.max_modulus);print(json.dumps({k:r[k] for k in ['total_rows','initial_grid_conditions','unique_profiles','wall_seconds','cpu_seconds','maximum_rss_kib','output_bytes']}))
