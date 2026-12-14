"""R3-005 producer: cyclic interval sweep and bounded-composition intersections."""
import argparse,collections,csv,gzip,hashlib,io,itertools,json,math,os,pathlib,platform,resource,subprocess,sys,tempfile,time
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));PLAN=ROOT/'research/r3-005/plan.json'
SOURCES=['experiments/r3_005.py','verification/r3_005_checker.py','research/r3-005/plan.json','research/r3-005/mathematics.md']
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def prime(n):return n>=2 and all(n%d for d in range(2,math.isqrt(n)+1))
def ab(M):
 vals=[(a,b) for a in range(2,math.isqrt(M)+1) for b in range(1,a) if a*a+a*b+b*b==M and math.gcd(b,M)==1]
 assert len(vals)==1,(M,vals);return vals[0]
def subjects(plan):return [(M,(M-1)//3,'discovery' if M<1250 else 'confirmation') for M in range(1001,1501) if M%3==1 and prime(M)]+[(r['M'],r['m'],'comparison') for r in plan['comparisons']]
def form(x):u,v=x;return (u+v,u-2*v,v-2*u)
def bounds(k,p,W):
 vals=[form(w) for w in W];return [2*k-p-max(v[i] for v in vals) for i in range(3)],[k+p+min(v[i] for v in vals) for i in range(3)]
def choose2(n):return (n+2)*(n+1)//2 if n>=0 else 0
def intersection(k,p,W):
 A,B=bounds(k,p,W);total=0
 for r in range(3):
  lo=[(-B[i]-r+2)//3 for i in range(3)];hi=[(A[i]-r)//3 for i in range(3)];width=[h-l+1 for h,l in zip(hi,lo)]
  if min(width)<=0:continue
  n=-r-sum(lo)
  for mask in range(8):total+=(-1 if mask.bit_count()%2 else 1)*choose2(n-sum(width[i] for i in range(3) if mask>>i&1))
 return total
def spline_terms(k,W):
 vals=[form(w) for w in W];c=[max(v[i] for v in vals) for i in range(3)];d=[min(v[i] for v in vals) for i in range(3)];out=collections.Counter()
 for r in range(3):
  lo=[(-k-d[i]-r+2)//3 for i in range(3)];hi=[(2*k-c[i]-r)//3 for i in range(3)];width=[h-l+1 for h,l in zip(hi,lo)]
  if min(width)<=0:continue
  for mask in range(8):out[r+sum(lo)+sum(width[i] for i in range(3) if mask>>i&1)]+=(-1 if mask.bit_count()%2 else 1)
 return out
def monotonicity_certificate(a,b,k):
 if any(type(x)is not int for x in [a,b,k]) or not a>b>0 or not 0<=k<=a+b-1:raise ValueError('norm class and bounded integer k required')
 b1=(a,-b);b2=(b,a+b);b3=(a+b,a);terms=collections.Counter()
 for factor,W in [(-3,[(0,0),b1]),(1,[(0,0),b1,b3]),(1,[(0,0),b2,b3])]:
  for theta,c in spline_terms(k,W).items():terms[theta]+=factor*c
 upper=k//2-1
 ps=sorted({0,upper}|{theta-2 for theta,c in terms.items() if c and 0<=theta-2<=upper}) if upper>=0 else []
 ds=[3*(k-2*p-1)+sum(c*max(0,p-theta+2) for theta,c in terms.items()) for p in ps]
 return {'a':a,'b':b,'k':k,'critical_p':ps,'differences':ds,'holds':all(x>=0 for x in ds),'scope':'all integer p toward balance for this fixed norm class and k; not universal a,b,k'}
def fibers(M,z,k,p):
 A=2*k-p;B=k+p;events=collections.Counter({0:0,M:0});base=0;points=0
 for v in range(-k,k+1):
  lo=max((v-A+1)//2,-B-v,2*v-B);hi=min(A-v,A+2*v,(B+v)//2)
  if hi<lo:continue
  length=hi-lo+1;points+=length;cycles,left=divmod(length,M);base+=cycles;s=(lo+z*v)%M
  if left:
   end=s+left
   if end<=M:events[s]+=1;events[end]-=1
   else:events[s]+=1;events[M]-=1;events[0]+=1;events[end-M]-=1
 at=0;last=0;hist=collections.Counter();segments=[];bits=0
 for x in sorted(events):
  if x>last:
   count=base+at;hist[count]+=x-last;segments.append(str(count)*(x-last));bits|=(((1<<(x-last))-1)<<last) if count else 0
  at+=events[x];last=x
 assert at==0 and sum(n*t for t,n in hist.items())==points and sum(hist.values())==M
 return points,hist,''.join(segments),format(bits,'x')
def thresholds(M,R):
 mask=(1<<M)-1;rows=[1];E=U=None;k=0
 def rot(b,r):return ((b<<r)|(b>>(M-r)))&mask if r else b
 while k<M:
  if k and E is None and any(b==mask for b in rows):E=k
  if all(b==mask for b in rows):U=k;break
  prev=rows;rows=[]
  for p in range(k+2):
   old=prev[0] if p==0 else prev[p-1];new=0
   for r in R:new|=rot(old,(-r)%M if p==0 else r)
   rows.append(new)
  k+=1
 assert U is not None and E is not None;return U,E # symmetry class: measured pure below separately

def family(M,m,block):
 a,b=ab(M);z=a*pow(b,-1,M)%M;R=sorted({0,1,z,z*z%M});assert len(R)==4 and (z*z+z+1)%M==0
 # Independent producer bitset pure threshold and triangular E/U.
 mask=(1<<M)-1;v=1;T=0
 while v!=mask:
  nxt=0
  for r in R:nxt|=((v<<r)|(v>>(M-r)))&mask if r else v
  v=nxt;T+=1;assert T<M
 U,E=thresholds(M,R);assert U==T and T<=a+b-1
 first=(2*a+b+2)//3;ks=sorted(set(range(first,T))|{0,max(0,first-1),E,T});b1=(a,-b);b2=(b,a+b);b3=(a+b,a);splits=[]
 for k in ks:
  for p in range(k//2+1):
   q=k-p;V,h,encoded,bits=fibers(M,z,k,p);es=[intersection(k,p,[(0,0),w]) for w in [b1,b2,b3]];fs=[intersection(k,p,[(0,0),b1,b3]),intersection(k,p,[(0,0),b2,b3])];pairs=sum(t*(t-1)//2*n for t,n in h.items());triples=sum(t*(t-1)*(t-2)//6*n for t,n in h.items());image=M-h[0]
   assert max(h)<=3 and sum(es)==pairs and sum(fs)==triples and V-sum(es)+sum(fs)==image
   splits.append({'record_id':f'R35S-{M}-{m}-{p}-{q}','family_id':f'R35F-{M}-{m}','M':M,'m':m,'k':k,'p':p,'q':q,'points':V,'image_count':image,'excess':V-image,'pair_count':pairs,'triple_count':triples,'histogram':[h[t] for t in range(4)],'fibers_0123':encoded,'residues_hex':bits,'edge_overlaps':es,'triangle_overlaps':fs,'full':image==M,'block':block,'complete':True})
 return {'record_id':f'R35F-{M}-{m}','M':M,'m':m,'a':a,'b':b,'z':z,'R':R,'block':block,'T':T,'E':E,'U':U,'norm_T':a+b-1,'first_collision':first,'ks':ks,'signed_rows':len(splits),'prime_class':prime(M),'complete':True},splits

def write(out,name,rows):
 fields=list(rows[0]);raw=b''.join(canonical(r)+b'\n' for r in rows);buf=io.StringIO();w=csv.DictWriter(buf,fields,lineterminator='\n');w.writeheader()
 for r in rows:w.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(list,dict,bool)) or v is None else str(v) for k,v in r.items()})
 cr=buf.getvalue().encode();(out/(name+'.jsonl.gz')).write_bytes(gzip.compress(raw,mtime=0));(out/(name+'.csv.gz')).write_bytes(gzip.compress(cr,mtime=0));return {'id':name,'path':name+'.jsonl.gz','csv':name+'.csv.gz','rows':len(rows),'fields':fields,'sha256':sha(raw),'csv_sha256':sha(cr)}
def produce(out):
 start=time.monotonic();plan=json.loads(PLAN.read_text());head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();src={p:sha((ROOT/p).read_bytes()) for p in SOURCES}
 for p,h in src.items():assert sha(subprocess.check_output(['git','show',head+':'+p],cwd=ROOT))==h
 ih=sha(canonical({'plan':plan,'sources':src}));families=[];splits=[]
 for M,m,block in subjects(plan):
  f,s=family(M,m,block)
  for row in [f,*s]:row.update(implementation_sha=head,input_hash=ih)
  families.append(f);splits.extend(s)
 assert len(families)+len(splits)<=50000;out.mkdir();ds=[write(out,'families',families),write(out,'collisions',splits)];man={'schema_version':'r3-005-data-1','source_sha':head,'source_hashes':src,'input_hash':ih,'plan_sha256':sha(PLAN.read_bytes()),'datasets':ds,'primary_rows':len(families)+len(splits),'families':len(families),'complete':True,'coverage':'predeclared critical k, every half split; reflection exact; omitted k already proved and boundary checked; no global integer-solvability assertion'};(out/'manifest.json').write_text(json.dumps(man,indent=2)+'\n');return {'status':'PASS','primary_rows':man['primary_rows'],'families':len(families),'split_rows':len(splits),'seconds':time.monotonic()-start,'rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
def pilot():
 from verification.r3_005_checker import calculate
 start=time.monotonic();measure=[]
 for M,m in [(37,12),(127,42),(343,98)]:
  t=time.monotonic();f,s=family(M,m,'calibration');gensec=time.monotonic()-t;r=calculate(M,m)
  units=M*(f['T']+1)*(f['T']+2)*2+(9*f['norm_T']**2+3*f['norm_T']+1)*len(f['ks'])*4+M*len(s)
  measure.append({'M':M,'rows':len(s),'generation_seconds':gensec,'independent_seconds':r['seconds'],'units':units,'T':f['T']})
 rate=(measure[-1]['generation_seconds']+measure[-1]['independent_seconds'])/measure[-1]['units'];overhead=max(0,max(x['generation_seconds']+x['independent_seconds']-rate*x['units'] for x in measure));work=0
 for M,m,block in subjects(json.loads(PLAN.read_text())):
  a,b=ab(M);T=a+b-1;first=(2*a+b+2)//3;ks=set(range(first,T))|{0,max(0,first-1),(2*T+2)//3,T};rows=sum(k//2+1 for k in ks);work+=M*(T+1)*(T+2)*2+(9*T*T+3*T+1)*len(ks)*4+M*rows
 estimate=3+1.25*(rate*work+overhead*len(subjects(json.loads(PLAN.read_text()))))
 if time.monotonic()-start>=5 or estimate>=50:raise RuntimeError(json.dumps({'pilot':measure,'projected':estimate,'reason':'calibration gate'}))
 return {'status':'PASS','calibration':measure,'projected_joint_seconds':estimate,'prediction_only':True,'seconds':time.monotonic()-start,'model':'largest observed class slope plus maximum nonnegative residual per family across all3pilots;1.25factor+3sec serialization; prediction only; parent deadline separate'}
def execute(out):
 if out.exists():raise ValueError('refuse overwrite')
 plan=json.loads(PLAN.read_text());start=time.monotonic();steps=[];tmp=pathlib.Path(tempfile.mkdtemp(prefix='r35-',dir=out.parent))/'data'
 def run(args):
  t=time.monotonic();r=subprocess.run([sys.executable,*args],cwd=ROOT,text=True,capture_output=True,timeout=max(.1,60-(time.monotonic()-start)))
  if r.returncode:raise RuntimeError(r.stdout+r.stderr)
  steps.append({'command':args,'seconds':time.monotonic()-t,'result':json.loads(r.stdout)})
 try:
  run(['experiments/r3_005.py','--worker','pilot']);run(['experiments/r3_005.py','--worker','produce','--output',str(tmp)]);run(['verification/r3_005_checker.py','--data',str(tmp)])
  r={'status':'PASS','complete':True,'stop_reason':'complete_fixed_scope','joint_seconds':time.monotonic()-start,'limits':plan['limits'],'steps':steps,'python':platform.python_version(),'platform':platform.platform(),'assessment':'owner separate arithmetic, not independent audit'};(tmp/'execution.json').write_text(json.dumps(r,indent=2)+'\n');size=sum(p.stat().st_size for p in tmp.iterdir());assert size<=50000000 and time.monotonic()-start<60;os.replace(tmp,out);return {**r,'saved_bytes':size}
 except Exception as e:
  (out.parent/'r3-005-incomplete.json').write_text(json.dumps({'status':'INCOMPLETE','reason':str(e),'seconds':time.monotonic()-start,'completed_steps':steps},indent=2)+'\n');raise
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--worker',choices=['pilot','produce']);ap.add_argument('--output',type=pathlib.Path,default=ROOT/'datasets/r3-005');a=ap.parse_args();resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));print(json.dumps(pilot() if a.worker=='pilot' else produce(a.output) if a.worker=='produce' else execute(a.output)))
