"""Independent R3-004 arithmetic: repeated powers and triangular signed set DP.
No producer or earlier arithmetic implementation is imported.
"""
import argparse,csv,gzip,hashlib,io,json,math,resource,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];FREEZE='672a44fa3e1b2406d13fe167c42e4e15fdfee8f0';csv.field_size_limit(50000000)
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def independent(M,m):
 R=set()
 for x in range(M):
  value=1
  for _ in range(m):value=value*x%M
  R.add(value)
 rows=[[{0}]];T=E=U=easy=None;full=set(range(M))
 for k in range(1,M):
  last=rows[-1];row=[]
  for p in range(k+1):
   if p==0:S={(x-r)%M for x in last[0] for r in R}
   else:S={(x+r)%M for x in last[p-1] for r in R}
   row.append(S)
  rows.append(row)
  if T is None and row[-1]==full:T=k
  if E is None and any(s==full for s in row):E=k
  if easy is None and set().union(*row)==full:easy=k
  if all(s==full for s in row):U=k;break
 if U is None:raise ValueError('positive bound')
 front=[next(q for q in range(U-p+1) if rows[p+q][p]==full) for p in range(T+1)]
 return {'image':sorted(R),'tau_plus':T,'tau_exists':E,'tau_all':U,'frontier':front,'easy':easy,'rows':rows}
def sieve():
 a=[True]*1001;a[:2]=[False,False]
 for p in range(2,32):
  if a[p]:
   for j in range(p*p,1001,p):a[j]=False
 return [p for p in range(7,1001) if a[p] and p%3==1]
def representation(P):
 found=[]
 for b in range(1,math.isqrt(P)+1):
  for a in range(b+1,math.isqrt(P)+1):
   if a*a+a*b+b*b==P:found.append((a,b))
 assert len(found)==1;return found[0]
def tables(data,man):
 assert [d['id'] for d in man['datasets']]==['families','signed'];out={}
 for d in man['datasets']:
  assert d['path']==d['id']+'.jsonl.gz' and d['csv']==d['id']+'.csv.gz'
  raw=gzip.decompress((data/d['path']).read_bytes());cr=gzip.decompress((data/d['csv']).read_bytes());assert sha(raw)==d['sha256'] and sha(cr)==d['csv_sha256'];rs=[json.loads(l) for l in raw.splitlines()];cs=list(csv.DictReader(io.StringIO(cr.decode())));assert len(rs)==len(cs)==d['rows'] and len({r['record_id'] for r in rs})==len(rs)
  for r,c in zip(rs,cs):
   assert set(r)==set(c)==set(d['fields'])
   for k,v in r.items():
    val=json.loads(c[k]) if isinstance(v,(list,dict,bool)) or v is None else int(c[k]) if type(v)is int else c[k]
    assert canonical(val)==canonical(v),(r['record_id'],k,'CSV')
  out[d['id']]=rs
 return out
def check(data):
 start=time.monotonic();pb=(ROOT/'research/r3-004/plan.json').read_bytes();assert subprocess.check_output(['git','show',FREEZE+':research/r3-004/plan.json'],cwd=ROOT)==pb;plan=json.loads(pb);man=json.loads((data/'manifest.json').read_text());assert man['schema_version']=='r3-004-data-1' and man['complete'] is True and man['plan_sha256']==sha(pb)
 assert set(man['source_hashes'])=={'experiments/r3_004.py','verification/r3_004_checker.py','experiments/r3_003.py','powersum/r3_additive.py','research/r3-004/plan.json'}
 for p,h in man['source_hashes'].items():assert sha((ROOT/p).read_bytes())==h==sha(subprocess.check_output(['git','show',man['source_sha']+':'+p],cwd=ROOT))
 assert man['input_hash']==sha(canonical({'plan':plan,'sources':man['source_hashes']}));ts=tables(data,man);fs={r['record_id']:r for r in ts['families']};signed={r['record_id']:r for r in ts['signed']};scope=[(P,(P-1)//3,True) for P in sieve()]+[(x['ell']**x['a'],x['m'],False) for x in plan['prime_powers']];covered=set();signedcovered=set();counter=[];comparisons=0;geo_points=0
 for M,m,prime in scope:
  rid=f'R34F-{M}-{m}';covered.add(rid);actual=fs[rid];r=independent(M,m);T,E,U=(r[k] for k in ['tau_plus','tau_exists','tau_all']);R=set(r['image']);block='discovery' if prime and M<=499 else 'confirmation' if prime else 'observed_comparison'
  if prime:
   a,b=representation(M);z=next(v for v in range(M) if b*v%M==a);assert R=={0,1,z,z*z%M} and z!=1 and (z*z+z+1)%M==0
   # Independent finite check of the proposed nearest-representative hexagon.
   image=set()
   for u in range(-T,T+1):
    for v in range(-T,T+1):
     hp=u+v+3*max(0,-u,-v);hm=-u-v+3*max(0,u,v)
     if hp<=T and hm<=T:image.add((u+v*z)%M);geo_points+=1
   assert image==set(range(M))
   assert T==a+b-1 and r['easy']==(2*a+b)//3
  else:a=b=z=None
  f={k:r[k] for k in ['image','tau_plus','tau_exists','tau_all','frontier']};fail={'balanced':[],'nondecrease':[],'monotonic':[]}
  for k,row in enumerate(r['rows'][:-1]):
   g=list(map(len,row))
   if g[k//2]<max(g):fail['balanced'].append(k)
   if min(g)<g[-1]:fail['nondecrease'].append(k)
   if any(g[p]>g[p+1] for p in range(k//2)):fail['monotonic'].append(k)
  f['failures']=fail;pred=[max(0,T-2*p,(T-p+1)//2) for p in range(T+1)]
  expected={'modulus':M,'m':m,'prime_class':prime,'block':block,'a':a,'b':b,'z':z,'unit_order':sum(math.gcd(x,M)==1 for x in R),'nonzero_nonunits':sorted(x for x in R if x and math.gcd(x,M)>1),**f,'geometry_frontier':r['frontier'] if prime else None,'geometry_points_examined':9*T*T+3*T+1 if prime else None,'known_pure':a+b-1 if prime else None,'known_easy':(2*a+b)//3 if prime else None,'easy_measured':r['easy'],'candidate_E':(2*T+2)//3 if prime else None,'candidate_frontier':pred if prime else None,'candidate_E_holds':E==(2*T+2)//3 if prime else None,'candidate_frontier_holds':f['frontier']==pred if prime else None,'optimal_splits':[[p,q] for p,q in enumerate(f['frontier']) if p+q==E],'record_id':rid,'domain':'residue_ring','quotient':'ordered','implementation_sha':man['source_sha'],'input_hash':man['input_hash'],'complete':True}
  assert canonical(actual)==canonical(expected),(rid,'family')
  for k,row in enumerate(r['rows']):
   for p,S in enumerate(row):
    q=k-p;sid=f'R34S-{M}-{m}-{p}-{q}';signedcovered.add(sid);bits=format(sum(1<<v for v in S),'x');e={'record_id':sid,'family_id':rid,'modulus':M,'m':m,'p':p,'q':q,'k':k,'residues_hex':bits,'residue_count':len(S),'pure_count':len(row[-1]),'delta':len(S)-len(row[-1]),'full':len(S)==M,'block':block,'implementation_sha':man['source_sha'],'input_hash':man['input_hash'],'complete':True,'guarantee_kind':'exact_finite_residue_set'};assert canonical(signed[sid])==canonical(e),(sid,'exact set')
    if prime and 3*k<2*a+b:assert len(S)==1+3*k*(k+1)//2+3*p*q
   comparisons+=k//2
  if prime and (E!=(2*T+2)//3 or f['frontier']!=pred):counter.append(rid)
 assert set(fs)==covered and set(signed)==signedcovered and man['prime_families']==len(sieve()) and man['comparison_families']==7 and man['primary_rows']==len(fs)+len(signed)<=50000
 return {'status':'PASS','prime_families':len(sieve()),'comparison_families':7,'family_rows':len(fs),'signed_rows':len(signed),'primary_rows':len(fs)+len(signed),'adjacent_comparisons':comparisons,'geometry_cover_points':geo_points,'candidate_counterexamples':counter,'seconds':time.monotonic()-start,'rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'scope':'independent finite arithmetic and geometry auxiliaries, not general proof or independent audit'}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=ROOT/'datasets/r3-004');a=ap.parse_args();resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));print(json.dumps(check(a.data)))
