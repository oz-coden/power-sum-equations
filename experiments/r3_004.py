"""Bounded order-three study; exact cyclic arithmetic plus integer lattice path."""
import argparse,csv,gzip,hashlib,io,json,math,os,platform,resource,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from experiments.r3_003 import profile
from powersum.r3_additive import members
PLAN=ROOT/'research/r3-004/plan.json'
SOURCES=['experiments/r3_004.py','verification/r3_004_checker.py','experiments/r3_003.py','powersum/r3_additive.py','research/r3-004/plan.json']
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def primes():return [P for P in range(7,1001) if P%3==1 and all(P%d for d in range(2,math.isqrt(P)+1))]
def ab(P):return next((a,b) for a in range(2,math.isqrt(P)+1) for b in range(1,a) if a*a+a*b+b*b==P)
def h(u,v):return max(u+v,u-2*v,v-2*u)
def lattice_frontier(M,z,T):
 # Complete bounded region D(T,T). Every improving q<=T is represented here.
 pts=[]
 for u in range(-2*T,2*T+1):
  for v in range(-2*T,2*T+1):
   hp=h(u,v);hm=h(-u,-v)
   if hp<=3*T and hm<=3*T:pts.append((hp,hm,(u+v*z)%M))
 out=[]
 for p in range(T+1):
  best=[T+1]*M
  for hp,hm,r in pts:
   q=max(0,(hp-p+1)//2,hm-2*p)
   if q<best[r]:best[r]=q
  out.append(max(best))
 return out,len(pts)
def family(M,m,prime):
 if prime:
  a,b=ab(M);z=a*pow(b,-1,M)%M;R={0,1,z,z*z%M};block='discovery' if M<=499 else 'confirmation'
 else:a=b=z=None;R={pow(x,m,M) for x in range(M)};block='observed_comparison'
 f=profile(sum(1<<x for x in R),M);T,E,U=(f[k] for k in ['tau_plus','tau_exists','tau_all']);ss=f.pop('sets_before_tau_all');ss.append([format((1<<M)-1,'x')]*(U+1))
 easy=next(k for k,arr in enumerate(ss) if __import__('functools').reduce(int.__or__,(int(x,16) for x in arr),0)==(1<<M)-1)
 theoretical=[max(0,T-2*p,(T-p+1)//2) for p in range(T+1)]
 if prime:geo,npts=lattice_frontier(M,z,T)
 else:geo,npts=None,None
 return {'modulus':M,'m':m,'prime_class':prime,'block':block,'a':a,'b':b,'z':z,'unit_order':sum(math.gcd(x,M)==1 for x in R),'nonzero_nonunits':sorted(x for x in R if x and math.gcd(x,M)>1),**f,'geometry_frontier':geo,'geometry_points_examined':npts,'known_pure':a+b-1 if prime else None,'known_easy':(2*a+b)//3 if prime else None,'easy_measured':easy,'candidate_E':(2*T+2)//3 if prime else None,'candidate_frontier':theoretical if prime else None,'candidate_E_holds':E==(2*T+2)//3 if prime else None,'candidate_frontier_holds':f['frontier']==theoretical if prime else None,'optimal_splits':[[p,q] for p,q in enumerate(f['frontier']) if p+q==E],'sets':ss}
def write(out,name,rows):
 raw=b''.join(canonical(r)+b'\n' for r in rows);cr=io.StringIO();fields=list(rows[0]);w=csv.DictWriter(cr,fieldnames=fields,lineterminator='\n');w.writeheader()
 for r in rows:w.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(list,dict,bool)) or v is None else str(v) for k,v in r.items()})
 cb=cr.getvalue().encode();(out/(name+'.jsonl.gz')).write_bytes(gzip.compress(raw,mtime=0));(out/(name+'.csv.gz')).write_bytes(gzip.compress(cb,mtime=0));return {'id':name,'path':name+'.jsonl.gz','csv':name+'.csv.gz','rows':len(rows),'fields':fields,'sha256':sha(raw),'csv_sha256':sha(cb)}
def produce(out):
 start=time.monotonic();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();sources={p:sha((ROOT/p).read_bytes()) for p in SOURCES}
 for p,v in sources.items():assert v==sha(subprocess.check_output(['git','show',head+':'+p],cwd=ROOT)),('uncommitted source',p)
 plan=json.loads(PLAN.read_text());ih=sha(canonical({'plan':plan,'sources':sources}));families=[];signed=[]
 scope=[(P,(P-1)//3,True) for P in primes()]+[(s['ell']**s['a'],s['m'],False) for s in plan['prime_powers']]
 for M,m,isprime in scope:
  f=family(M,m,isprime);ss=f.pop('sets');rid=f'R34F-{M}-{m}';f.update(record_id=rid,domain='residue_ring',quotient='ordered',implementation_sha=head,input_hash=ih,complete=True);families.append(f)
  for k,arr in enumerate(ss):
   pure=int(arr[-1],16).bit_count()
   for p,bits in enumerate(arr):
    v=int(bits,16);q=k-p;signed.append({'record_id':f'R34S-{M}-{m}-{p}-{q}','family_id':rid,'modulus':M,'m':m,'p':p,'q':q,'k':k,'residues_hex':bits,'residue_count':v.bit_count(),'pure_count':pure,'delta':v.bit_count()-pure,'full':v==(1<<M)-1,'block':f['block'],'implementation_sha':head,'input_hash':ih,'complete':True,'guarantee_kind':'exact_finite_residue_set'})
 if len(families)+len(signed)>50000:raise ValueError('primary row cap')
 out.mkdir();ds=[write(out,'families',families),write(out,'signed',signed)];man={'schema_version':'r3-004-data-1','source_sha':head,'source_hashes':sources,'input_hash':ih,'plan_sha256':sha(PLAN.read_bytes()),'datasets':ds,'prime_families':len(primes()),'comparison_families':len(plan['prime_powers']),'primary_rows':len(families)+len(signed),'complete':True,'coverage':'one exact order-three image per primeP<=1000 P=1mod3;7 selected prime-power/other-order controls; every split k<=U, higher k via persistence','scope':'local residues only, general Subject degree64 cap unchanged'};(out/'manifest.json').write_text(json.dumps(man,indent=2)+'\n')
 return {'status':'PASS','seconds':time.monotonic()-start,'rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'families':len(families),'signed_rows':len(signed)}
def calibration():
 from verification.r3_004_checker import independent
 start=time.monotonic();values=[]
 for M,m,prime in [(37,12,True),(487,162,True),(343,2,False)]:
  t=time.monotonic();f=family(M,m,prime);r=independent(M,m);assert f['image']==r['image'] and f['frontier']==r['frontier'];T=f['tau_plus'];units=(f['tau_all']+1)*(f['tau_all']+2)//2*M*len(f['image']);values.append({'M':M,'m':m,'T':T,'image_count':len(f['image']),'joint_seconds':time.monotonic()-t,'units':units})
 sparse=values[1];dense=values[2];weight=sum(((sum(ab(P))-1+1)*(sum(ab(P))-1+2)//2)*P*4 for P in primes());prediction=1.5*(sparse['joint_seconds']/sparse['units']*weight+dense['joint_seconds']*7)+3
 if time.monotonic()-start>5 or prediction>50:raise TimeoutError('calibration gate '+str(prediction))
 return {'status':'PASS','values':values,'projected_formal_seconds':prediction,'seconds':time.monotonic()-start,'model':'sparse weighted exact signed cell*modulus*image-size proxy, separate dense pilot, factor1.5 plus3seconds serialization; a prediction, not deadline guarantee'}
def execute(output):
 if output.exists():raise ValueError('refuse overwrite')
 plan=json.loads(PLAN.read_text());start=time.monotonic();tmp=Path(tempfile.mkdtemp(prefix='r34-',dir=output.parent))/'data';steps=[]
 def run(args):
  t=time.monotonic();r=subprocess.run([sys.executable,*args],cwd=ROOT,text=True,capture_output=True,timeout=max(.1,60-(time.monotonic()-start)))
  if r.returncode:raise RuntimeError(r.stdout+r.stderr)
  steps.append({'command':args,'seconds':time.monotonic()-t,'result':json.loads(r.stdout)})
 try:
  run(['experiments/r3_004.py','--worker','pilot']);run(['experiments/r3_004.py','--worker','produce','--output',str(tmp)]);run(['verification/r3_004_checker.py','--data',str(tmp)])
  result={'status':'PASS','complete':True,'stop_reason':'complete_fixed_scope','joint_seconds':time.monotonic()-start,'limits':plan['limits'],'measurements':steps,'python':platform.python_version(),'platform':platform.platform(),'assessment':'implementation-owner separate arithmetic paths, not independent audit'};(tmp/'execution.json').write_text(json.dumps(result,indent=2)+'\n');size=sum(p.stat().st_size for p in tmp.iterdir());assert size<=50000000 and time.monotonic()-start<60;os.replace(tmp,output);return {**result,'saved_bytes':size}
 except Exception as e:
  (output.parent/'r3-004-incomplete.json').write_text(json.dumps({'status':'INCOMPLETE','stop_reason':type(e).__name__,'detail':str(e),'seconds':time.monotonic()-start,'completed_steps':steps},indent=2)+'\n');raise
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--worker',choices=['pilot','produce']);ap.add_argument('--output',type=Path,default=ROOT/'datasets/r3-004');a=ap.parse_args();resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));print(json.dumps(calibration() if a.worker=='pilot' else produce(a.output) if a.worker=='produce' else execute(a.output)))
