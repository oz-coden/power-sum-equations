"""Frozen R3-001 experiment: measured pilot, formula producer, separate direct checker."""
import argparse,csv,gzip,hashlib,io,json,os,platform,resource,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from powersum.r3_residues import canonical,metrics,block,family,signed_family,members
from powersum.residue4 import profile
SOURCES=['experiments/r3_001.py','experiments/r3_001-spec.json','powersum/r3_residues.py','powersum/residue4.py','verification/r3_001_checker.py','research/r3-001/mathematics.md','research/r3-001/hypothesis-freeze.json']
def sha(b):return hashlib.sha256(b).hexdigest()
def write(out,name,rows):
 raw=b''.join(canonical(r)+b'\n' for r in rows);data=gzip.compress(raw,mtime=0);(out/(name+'.jsonl.gz')).write_bytes(data);fields=list(dict.fromkeys(k for r in rows for k in r));buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=fields,lineterminator='\n');w.writeheader()
 for r in rows:w.writerow({k:json.dumps(v,separators=(',',':'),ensure_ascii=False) if isinstance(v,(list,dict,bool)) or v is None else v for k,v in r.items()})
 csvdata=gzip.compress(buf.getvalue().encode(),mtime=0);(out/(name+'.csv.gz')).write_bytes(csvdata)
 return {'id':name,'path':name+'.jsonl.gz','csv':name+'.csv.gz','fields':fields,'rows':len(rows),'bytes':len(raw),'compressed_bytes':len(data),'sha256':sha(raw),'csv_sha256':sha(gzip.decompress(csvdata))}
def generate(out,pilot=False):
 resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();plan=json.loads((ROOT/'experiments/r3_001-spec.json').read_text());head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();hashes={p:sha((ROOT/p).read_bytes()) for p in SOURCES}
 for p,h in hashes.items():
  if sha(subprocess.check_output(['git','show',head+':'+p],cwd=ROOT))!=h:raise ValueError('commit sources before formal generation '+p)
 specification={'version':'r3-001-1','plan':plan,'mode':'pilot1000' if pilot else 'allocated48040'};input_hash=sha(canonical({'specification':specification,'sources':hashes}));entries=[];pool=[];rows=[]
 def base(rid,m,M):return {'record_id':rid,'n':m,'m':m,'modulus':M,'domain':'residue_ring','quotient':'ordered','complete':True,'scope':'finite_residue_ring','guarantee_kind':'exact','block':block(M),'implementation_sha':head,'input_hash':input_hash}
 end=1010 if pilot else plan['power']['planned_moduli'][1]
 for M in range(1001,end+1):
  for m in range(1,101):
   r={**base(f'R3P-{M}-{m}',m,M),**metrics(m,M),'image_id':None}
   if M in [1001,1024,1089,1225,1369] and m in [1,2,3,4,5,6,8,12,24,60,100]:
    f=profile(m,M);rid=f'R3I-{M}-{m}';r['image_id']=rid;pool.append({'record_id':rid,'modulus':M,'residues':list(f),'fibers':[[v,str(c)] for v,c in f.items()],'implementation_sha':head,'input_hash':input_hash})
   rows.append(r)
  if M%50==0 or M==end:
   entries.append(write(out,f'power-wide-{len(entries):02d}',rows));rows=[]
  if time.perf_counter()-start>55:raise TimeoutError('producer time budget; no complete manifest')
 if pool:
  pe=write(out,'image-pool',pool)
  for e in entries:e['image_pool']=pe
 signed=[];sat=[]
 if not pilot:
  K=plan['signed']['maximum_terms']
  for M in plan['signed']['moduli']:
   for m in plan['signed']['degrees']:
    R,table,tau=signed_family(m,M,K);sym=set(R)=={(-v)%M for v in R};best=all_tau=None
    for k in range(K+1):
     fulls=[]
     for p in range(k+1):
      q=k-p;rs=members(table[p,q],M);fulls.append(len(rs)==M);signed.append({**base(f'R3S-{M}-{m}-{p}-{q}',m,M),'p':p,'q':q,'k':k,'residues':rs,'residue_count':str(len(rs)),'density_numerator':str(len(rs)),'density_denominator':str(M),'density_approx':len(rs)/M,'pure_count':str(table[k,0].bit_count()),'gain_over_pure':len(rs)-table[k,0].bit_count(),'full':len(rs)==M,'negation_invariant':sym,'group_family':family(M)})
     if any(fulls) and best is None:best=k
     if all(fulls) and all_tau is None:all_tau=k
    sat.append({**base(f'R3T-{M}-{m}',m,M),'minimum_positive_terms':tau,'best_threshold_in_window':best,'all_splits_threshold_in_window':all_tau,'window_maximum_terms':K,'universal_upper':M-1 if m else None,'negation_invariant':sym,'group_family':family(M),'scope_notice':'null window threshold means not attained by k<=10; degree zero has no saturation'})
  entries.extend([write(out,'signed-wide',signed),write(out,'saturation-wide',sat)])
 data_bytes=sum(p.stat().st_size for p in out.iterdir() if p.is_file());elapsed=time.perf_counter()-start
 result={'schema_version':'r3-001-1','specification':specification,'implementation_sha':head,'source_hashes':hashes,'input_hash':input_hash,'datasets':entries,'total_rows':sum(e['rows'] for e in entries),'complete':True,'stop_reason':'complete_allocated_scope','requested_power_conditions':50000,'completed_power_conditions':(end-1000)*100,'unexecuted_power_moduli':[end+1,1500],'unexecuted_reason':'initial pilot only' if pilot else 'predeclared 48040-row combined allocation; not a claim of full 50000-power completion','generation':{'wall_seconds':elapsed,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'saved_data_bytes':data_bytes},'limits':plan['limits'],'environment':{'python':platform.python_version(),'platform':platform.platform()},'auxiliary_pools':[pe] if pool else []}
 if result['total_rows']>50000 or data_bytes>50000000 or elapsed>55:raise ValueError('generation resource budget')
 (out/'manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');return result
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--pilot',action='store_true');a=ap.parse_args();r=generate(a.output,a.pilot);print(json.dumps({'status':'PASS','rows':r['total_rows'],'generation':r['generation']}))
