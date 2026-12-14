"""Fixed local counterexample study; arbitrary precision, bounded subprocesses."""
import argparse,csv,gzip,hashlib,io,json,math,os,platform,resource,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from powersum.r3_additive import add,negate,members
PLAN=ROOT/'research/r3-003/plan.json'
SOURCES=['experiments/r3_003.py','verification/r3_003_checker.py','powersum/r3_additive.py','research/r3-003/plan.json']
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def factors(M):
 out=[];d=2
 while d*d<=M:
  if M%d==0:
   a=0;v=1
   while M%d==0:M//=d;a+=1;v*=d
   out.append((d,a,v))
  d+=1
 if M>1:out.append((M,1,M))
 return out
def end(M):
 fs=factors(M);return max(a for l,a,v in fs)+math.lcm(*[(v//l*(l-1))//(2 if l==2 and a>=3 else 1) for l,a,v in fs])-1
def scope(plan):
 out={M:list(range(1,end(M)+1)) for M in range(*[plan['core']['moduli'][0],plan['core']['moduli'][1]+1])}
 for M in plan['targeted']['moduli']:out[M]=sorted(set(out.get(M,[])+plan['targeted']['degrees']))
 return out
def profile(R,M):
 full=(1<<M)-1;pure=[1]
 while pure[-1]!=full:
  pure.append(add(pure[-1],R,M))
  if len(pure)>M:raise ValueError('upper bound')
 T=len(pure)-1;minus=[negate(x,M) for x in pure];front=[];q=T
 for p in range(T+1):
  while q and add(pure[p],minus[q-1],M)==full:q-=1
  front.append(q)
 E=min(p+q for p,q in enumerate(front));U=max(p+q for p,q in enumerate(front))
 slices=[];fail={'balanced':[],'nondecrease':[],'monotonic':[]}
 for k in range(U):
  sets=[full if p>=T or k-p>=T else add(pure[p],minus[k-p],M) for p in range(k+1)];g=[x.bit_count() for x in sets]
  # Every potential failure at k>=U is excluded by full frontier, not sampling.
  if g[k//2]!=max(g):fail['balanced'].append(k)
  if min(g)<g[k]:fail['nondecrease'].append(k)
  if any(g[p]>g[p+1] for p in range(k//2)):fail['monotonic'].append(k)
  slices.append([format(x,'x') for x in sets])
 return {'image':members(R,M),'tau_plus':T,'tau_exists':E,'tau_all':U,'frontier':front,'sets_before_tau_all':slices,'failures':fail}
def write(out,name,rows):
 raw=b''.join(canonical(r)+b'\n' for r in rows);packed=gzip.compress(raw,mtime=0);(out/(name+'.jsonl.gz')).write_bytes(packed)
 fields=list(rows[0]);buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=fields,lineterminator='\n');w.writeheader()
 for row in rows:w.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(list,dict,bool)) or v is None else str(v) for k,v in row.items()})
 cr=buf.getvalue().encode();(out/(name+'.csv.gz')).write_bytes(gzip.compress(cr,mtime=0))
 return {'id':name,'path':name+'.jsonl.gz','csv':name+'.csv.gz','rows':len(rows),'fields':fields,'sha256':sha(raw),'csv_sha256':sha(cr),'uncompressed_bytes':len(raw),'compressed_bytes':len(packed)}
def produce(out):
 start=time.monotonic();plan=json.loads(PLAN.read_text());sc=scope(plan);head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();source={p:sha((ROOT/p).read_bytes()) for p in SOURCES}
 for p,h in source.items():
  if sha(subprocess.check_output(['git','show',head+':'+p],cwd=ROOT))!=h:raise ValueError('uncommitted source '+p)
 input_hash=sha(canonical({'plan':plan,'sources':source}));rows=[];mapping={};cache={};cells=0
 def get(m,M):
  R=sum(1<<r for r in {pow(x,m,M) for x in range(M)})
  if (M,R) not in cache:cache[M,R]=profile(R,M)
  return R,cache[M,R]
 for M,degrees in sorted(sc.items()):
  groups={}
  for m in degrees:
   R,f=get(m,M);groups.setdefault(R,[]).append(m)
  for R,ms in groups.items():
   f=cache[M,R];rid=f'R33F-{M}-{ms[0]}';block='confirmation' if M in plan['targeted']['confirmation_moduli'] or 129<=M<=160 else 'discovery'
   r={'record_id':rid,'modulus':M,'m':ms[0],'equivalent_degrees':ms,'block':block,'domain':'residue_ring','quotient':'ordered','complete':True,'guarantee_kind':'exact_finite_residue_profile','implementation_sha':head,'input_hash':input_hash,**f};rows.append(r)
   for m in ms:mapping[M,m]=r
   cells+=sum(len(s) for s in f['sets_before_tau_all'])
 crt=[]
 for M,degrees in sorted(sc.items()):
  fs=factors(M)
  if len(fs)<2:continue
  for m in degrees:
   components=[];fronts=[]
   for l,a,v in fs:
    R,f=get(m,v);components.append({'modulus':v,'image':members(R,v),'tau_plus':f['tau_plus'],'tau_exists':f['tau_exists'],'tau_all':f['tau_all'],'frontier':f['frontier']});fronts.append(f['frontier'])
   target=mapping[M,m];T=max(c['tau_plus'] for c in components);front=[max(f[p] if p<len(f) else 0 for f in fronts) for p in range(T+1)]
   crt.append({'record_id':f'R33C-{M}-{m}','modulus':M,'m':m,'family_id':target['record_id'],'components':components,'component_max_exists':max(c['tau_exists'] for c in components),'product_exists':target['tau_exists'],'intersection_frontier':front,'h01_holds':target['tau_exists']==max(c['tau_exists'] for c in components)})
 out.mkdir();entries=[write(out,'families',rows),write(out,'crt',crt)]
 manifest={'schema_version':'r3-003-data-1','plan_sha256':sha(PLAN.read_bytes()),'source_sha':head,'source_hashes':source,'input_hash':input_hash,'datasets':entries,'primary_rows':len(rows)+len(crt),'logical_exponent_conditions':sum(map(len,sc.values())),'exact_image_representatives':len(rows),'exact_signed_cells_stored':cells,'crt_conditions':len(crt),'complete':True,'scope':'core all exponents via proved period; targeted selected degrees; all k via full frontier, never integer global solvability','discovery_and_confirmation':'separate predeclared family labels, algebraically dependent, not statistical independence'}
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 return {'status':'PASS','wall_seconds':time.monotonic()-start,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,**{k:manifest[k] for k in ['primary_rows','logical_exponent_conditions','exact_image_representatives','exact_signed_cells_stored','crt_conditions']}}
def pilot():
 from verification.r3_003_checker import independent_profile
 plan=json.loads(PLAN.read_text());start=time.monotonic();values=[]
 for m,M in plan['calibration']['families']:
  t=time.monotonic();R={pow(x,m,M) for x in range(M)};a=profile(sum(1<<r for r in R),M);b=independent_profile(R,M);assert a==b;values.append({'m':m,'M':M,'seconds':time.monotonic()-t,'cells':sum(map(len,a['sets_before_tau_all']))})
 if time.monotonic()-start>3:raise TimeoutError('pilot cap')
 work_upper=sum(M*M*(M+1)//2 for M in scope(plan));rate=max(v['seconds']/max(1,v['cells']*v['M']) for v in values)
 return {'status':'PASS','values':values,'wall_seconds':time.monotonic()-start,'coarse_one_image_per_modulus_cell_scan_upper':work_upper,'seconds_at_slowest_pilot_rate_for_that_proxy':rate*work_upper,'estimate_notice':'pilot calibrates paths; hard total deadline remains authoritative; no scope adaptation'}
def limit():resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
def execute(output):
 if output.exists():raise ValueError('refuse overwrite')
 start=time.monotonic();tmp=Path(tempfile.mkdtemp(prefix='r33-',dir=output.parent))/ 'data';measure=[]
 def run(args):
  t=time.monotonic();r=subprocess.run([sys.executable,*args],cwd=ROOT,text=True,capture_output=True,timeout=max(.1,60-(time.monotonic()-start)))
  if r.returncode:raise RuntimeError(r.stderr+r.stdout)
  measure.append({'command':args,'seconds':time.monotonic()-t,'result':json.loads(r.stdout)})
 try:
  run(['experiments/r3_003.py','--worker','pilot']);run(['experiments/r3_003.py','--worker','produce','--output',str(tmp)]);run(['verification/r3_003_checker.py','--data',str(tmp)])
  result={'status':'PASS','complete':True,'stop_reason':'complete_fixed_plan','joint_wall_seconds':time.monotonic()-start,'limits':json.loads(PLAN.read_text())['limits'],'measurements':measure,'python':platform.python_version(),'platform':platform.platform(),'assessment':'implementation-owner separate arithmetic paths, not independent audit'}
  (tmp/'execution.json').write_text(json.dumps(result,indent=2)+'\n');size=sum(p.stat().st_size for p in tmp.iterdir());assert size<=50000000 and time.monotonic()-start<60
  os.replace(tmp,output);return {**result,'saved_bytes':size}
 except Exception as e:
  failure={'status':'INCOMPLETE','stop_reason':type(e).__name__,'detail':str(e),'measurements':measure,'seconds':time.monotonic()-start};(output.parent/'r3-003-incomplete.json').write_text(json.dumps(failure,indent=2)+'\n');raise
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--worker',choices=['pilot','produce']);ap.add_argument('--output',type=Path,default=ROOT/'datasets/r3-003');a=ap.parse_args();limit();print(json.dumps(pilot() if a.worker=='pilot' else produce(a.output) if a.worker=='produce' else execute(a.output)))
