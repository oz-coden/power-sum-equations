"""Independent direct finite-ring verifier. No powersum or producer imports."""
import argparse,csv,gzip,hashlib,io,json,math,resource,subprocess,time
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def need(v,msg):
 if not v:raise ValueError(msg)
@lru_cache(None)
def factor(N):
 ans=[];p=2
 while p*p<=N:
  if N%p==0:
   e=0
   while N%p==0:N//=p;e+=1
   ans.append((p,e))
  p+=1
 if N>1:ans.append((N,1))
 return tuple(ans)
@lru_cache(None)
def unit_group(M):
 d=defaultdict(list)
 for p,a in factor(M):
  orders=[(p-1)*p**(a-1)] if p!=2 or a<=2 else [2,2**(a-2)]
  for order in orders:
   for r,b in factor(order):d[r].append(b)
 return [[p,sorted(d[p])] for p in sorted(d)]
def group_block(M):return 'holdout' if hashlib.sha256(canonical(unit_group(M))).digest()[0]%3==0 else 'discovery'
def read(e,out):
 packed=(out/e['path']).read_bytes();raw=gzip.decompress(packed);need(len(packed)==e['compressed_bytes'] and len(raw)==e['bytes'] and digest(raw)==e['sha256'],'JSONL hash/bytes');rs=[json.loads(l) for l in raw.splitlines()];need(len(rs)==e['rows'] and len({r['record_id'] for r in rs})==len(rs),'row identities')
 csvraw=gzip.decompress((out/e['csv']).read_bytes());need(digest(csvraw)==e['csv_sha256'],'CSV hash');cr=list(csv.DictReader(io.StringIO(csvraw.decode())));need(len(cr)==len(rs),'CSV count')
 for a,b in zip(rs,cr):
  for k in e['fields']:
   v=a.get(k);text=b[k];actual=json.loads(text) if isinstance(v,(list,dict,bool)) or v is None else int(text) if type(v) is int else float(text) if type(v) is float else text
   need(actual==v,'CSV/JSONL semantic mismatch '+k)
 return rs
def plus(A,B,M):
 if len(A)==M or len(B)==M:return set(range(M))
 return {(a+b)%M for a in A for b in B}
@lru_cache(None)
def positive_tau(m,M):
 if m==0:return None
 R={pow(x,m,M) for x in range(M)};S={0}
 for k in range(M):
  if len(S)==M:return k
  S=plus(S,R,M)
 raise ValueError('saturation bound violated')
def verify(out,seconds=60):
 resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));start=time.perf_counter();manifest=json.loads((out/'manifest.json').read_text());need(manifest['schema_version']=='r3-001-1' and manifest['complete'] is True and manifest['stop_reason']=='complete_allocated_scope','manifest scope');need(digest(canonical({'specification':manifest['specification'],'sources':manifest['source_hashes']}))==manifest['input_hash'],'input hash')
 for path,h in manifest['source_hashes'].items():need(digest((ROOT/path).read_bytes())==h and digest(subprocess.check_output(['git','show',manifest['implementation_sha']+':'+path],cwd=ROOT))==h,'source commit/hash')
 seen=set();groups=defaultdict(list);saturations=[];block_counts=Counter();predictions=Counter();pool={};all_ids=set()
 for e in manifest['auxiliary_pools']:
  for r in read(e,out):pool[r['record_id']]=r
 for e in manifest['datasets']:
  rs=read(e,out)
  for r in rs:
   need(r['record_id'] not in all_ids,'cross-dataset duplicate');all_ids.add(r['record_id']);need(r['implementation_sha']==manifest['implementation_sha'] and r['input_hash']==manifest['input_hash'],'row provenance');need(r['block']==group_block(r['modulus']),'family block');block_counts[r['block']]+=1
  if e['id'].startswith('power-wide-'):
   units={}
   for r in rs:
    m,M=r['m'],r['modulus'];need(type(m) is int and 1<=m<=100 and 1001<=M<=1400 and r['n']==m and r['record_id']==f'R3P-{M}-{m}','power subject');need((m,M) not in seen,'duplicate condition');seen.add((m,M))
    f=Counter(pow(x,m,M) for x in range(M));hist=Counter(f.values());fs=factor(M);phi=math.prod((p-1)*p**(a-1) for p,a in fs);unit_count=sum(math.gcd(v,M)==1 for v in f);A=max(a for _,a in fs);lam=math.lcm(*(2**(a-2) if p==2 and a>=3 else (p-1)*p**(a-1) for p,a in fs));sym=set(f)=={(-v)%M for v in f}
    check={'residue_count':str(len(f)),'theory_count':str(len(f)),'difference':'0','density_numerator':str(len(f)),'density_denominator':str(M),'fiber_histogram':[[str(k),str(v)] for k,v in sorted(hist.items())],'fiber_min':str(min(f.values())),'fiber_max':str(max(f.values())),'zero_fiber':str(f[0]),'unit_image_count':str(unit_count),'nonunit_image_count':str(len(f)-unit_count),'unit_input_count':str(phi),'nonunit_input_count':str(M-phi),'uniform_fibers':len(hist)==1,'permutation':len(f)==M,'negation_invariant':sym,'eventual_start':A,'function_period':lam,'minimum_eventual_image_count':str(2**len(fs)),'period_minimum_attained':m>=A and len(f)==2**len(fs),'factorization':[[p,a] for p,a in fs],'group_family':unit_group(M)}
    need(all(r[k]==v and type(r[k]) is type(v) for k,v in check.items()),'direct power summary '+r['record_id']);need(r['density_approx']==len(f)/M and r['zero_share_approx']==f[0]/M and r['max_fiber_share_approx']==max(f.values())/M,'approximate views')
    if m>=A:need((len(f)==2**len(fs))==(m%lam==0),'P01 minimum certificate');predictions['P01_'+r['block']]+=1
    predictions['P02_'+r['block']]+=1;predictions['P04_'+r['block']]+=1
    if r['image_id'] is not None:
     p=pool[r['image_id']];need(p['modulus']==M and p['residues']==sorted(f) and dict((v,int(c)) for v,c in p['fibers'])==dict(f),'full image pool')
    if time.perf_counter()-start>seconds:raise TimeoutError('independent verification deadline')
  elif e['id']=='signed-wide':
   for r in rs:groups[r['m'],r['modulus']].append(r)
  elif e['id']=='saturation-wide':saturations=rs
  else:raise ValueError('unknown family')
 end=max(M for m,M in seen);need(seen=={(m,M) for M in range(1001,end+1) for m in range(1,101)},'complete power rectangle')
 expected_plan=manifest['specification']['plan'];pilot=manifest['specification']['mode']=='pilot1000'
 need(len(seen)==manifest['completed_power_conditions'] and end==(1010 if pilot else expected_plan['power']['planned_moduli'][1]),'realized power allocation')
 if not pilot:
  K=expected_plan['signed']['maximum_terms'];need(set(groups)=={(m,M) for m in expected_plan['signed']['degrees'] for M in expected_plan['signed']['moduli']},'signed family coverage');sat_by={(r['m'],r['modulus']):r for r in saturations};need(len(sat_by)==len(groups)==len(saturations),'saturation coverage')
  for (m,M),rows in groups.items():
   R={pow(x,m,M) for x in range(M)};P=[{0}]
   for k in range(K):P.append(plus(P[-1],R,M))
   need({(r['p'],r['q']) for r in rows}=={(p,k-p) for k in range(K+1) for p in range(k+1)} and len(rows)==66,'sign split coverage');full_by=defaultdict(list)
   for r in rows:
    p,q=r['p'],r['q'];S=plus(P[p],{(-v)%M for v in P[q]},M);need(r['record_id']==f'R3S-{M}-{m}-{p}-{q}' and r['k']==p+q and r['residues']==sorted(S) and r['residue_count']==str(len(S)) and r['pure_count']==str(len(P[p+q])) and r['gain_over_pure']==len(S)-len(P[p+q]) and r['full']==(len(S)==M),'independent signed convolution');need(r['negation_invariant']==(R=={(-v)%M for v in R}),'sign symmetry');full_by[p+q].append(len(S)==M)
    if r['negation_invariant']:need(S==P[p+q],'P02 exact split sets');predictions['signed_'+r['block']]+=1
   s=sat_by[m,M];tau=positive_tau(m,M);need(s['minimum_positive_terms']==tau,'positive saturation');best=next((k for k,v in sorted(full_by.items()) if any(v)),None);all_tau=next((k for k,v in sorted(full_by.items()) if all(v)),None);need(s['best_threshold_in_window']==best and s['all_splits_threshold_in_window']==all_tau,'finite saturation thresholds')
   if m:need(tau==max(positive_tau(m,p**a) for p,a in factor(M)),'P03 CRT threshold');predictions['P03_'+s['block']]+=1
   if time.perf_counter()-start>seconds:raise TimeoutError('independent signed deadline')
 need(len(all_ids)==manifest['total_rows']<=50000,'new-row contract');need(sum(p.stat().st_size for p in out.iterdir() if p.is_file())<=50000000,'saved-byte contract')
 return {'status':'PASS','source_sha':manifest['implementation_sha'],'input_hash':manifest['input_hash'],'power_conditions':len(seen),'signed_conditions':sum(map(len,groups.values())),'saturation_rows':len(saturations),'total_rows':len(all_ids),'independent_power_base_evaluations':sum(M for m,M in seen),'blocks':dict(block_counts),'predictions':dict(predictions),'wall_seconds':time.perf_counter()-start,'maximum_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'arithmetic':'full-base pow and separate set convolution; no producer imports','scope':'finite exact checks plus proof auxiliaries; not a general formal proof'}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--data',required=True,type=Path);ap.add_argument('--seconds',type=float,default=60);ap.add_argument('--output',type=Path);a=ap.parse_args();r=verify(a.data,a.seconds)
 if a.output:a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(r,ensure_ascii=False))
