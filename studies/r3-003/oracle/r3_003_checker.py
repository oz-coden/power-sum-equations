"""Independent arithmetic for R3-003: no producer or cyclic-bitset imports."""
import argparse,csv,gzip,hashlib,io,json,math,resource,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
csv.field_size_limit(50000000)
FREEZE='cc4866cd6f935049632d3731a8c87260b9d8ed0f'
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def independent_profile(R,M):
 allres=set(range(M));R=set(R);pure=[{0}]
 while pure[-1]!=allres:
  pure.append({(a+b)%M for a in pure[-1] for b in R})
  if len(pure)>M:raise ValueError('saturation bound')
 T=len(pure)-1;negative=[{(-r)%M for r in A} for A in pure];w=(M.bit_length()+7)//8;encoded={}
 def pack(A):
  key=frozenset(A)
  if key not in encoded:
   b=bytearray(M*w)
   for a in A:b[a*w]=1
   encoded[key]=int.from_bytes(b,'little')
  return encoded[key]
 def mixed(p,q):
  if p>=T or q>=T:return allres
  # Product coefficients <=M; base256**w>M prevents carries. Fold indices modM.
  raw=(pack(pure[p])*pack(negative[q])).to_bytes((2*M-1)*w,'little')
  return {r for r in range(M) if any(raw[r*w:(r+1)*w]) or (r+M<2*M-1 and any(raw[(r+M)*w:(r+M+1)*w]))}
 front=[]
 for p in range(T+1):
  # Independent binary search; does not use the producer's moving frontier.
  lo=0;hi=T
  while lo<hi:
   q=(lo+hi)//2
   if mixed(p,q)==allres:hi=q
   else:lo=q+1
  front.append(lo)
 E=min(p+q for p,q in enumerate(front));U=max(p+q for p,q in enumerate(front));slices=[];fail={'balanced':[],'nondecrease':[],'monotonic':[]}
 for k in range(U):
  sets=[mixed(p,k-p) for p in range(k+1)];g=list(map(len,sets))
  if g[k//2]<max(g):fail['balanced'].append(k)
  if any(v<g[-1] for v in g):fail['nondecrease'].append(k)
  if any(a>b for a,b in zip(g[:k//2],g[1:k//2+1])):fail['monotonic'].append(k)
  slices.append([format(sum(2**r for r in A),'x') for A in sets])
 return {'image':sorted(R),'tau_plus':T,'tau_exists':E,'tau_all':U,'frontier':front,'sets_before_tau_all':slices,'failures':fail}
def core_end(M):
 # Independently compute the exponent of the complete unit group, without
 # the producer's prime-power Carmichael formula or exponent reduction.
 exponent=1
 for u in range(1,M):
  if math.gcd(u,M)==1:
   v=u;order=1
   while v!=1:v=v*u%M;order+=1
   exponent=math.lcm(exponent,order)
 rem=M;A=1;d=2
 while d<=rem:
  a=0
  while rem%d==0:rem//=d;a+=1
  A=max(A,a);d+=1
 return A+exponent-1
def direct_images(M,degrees):
 values=[1]*M;out={};wanted=set(degrees)
 for m in range(1,max(degrees)+1):
  values=[v*x%M for x,v in enumerate(values)]
  if m in wanted:out[m]=set(values)
 return out
def prime_powers(M):
 out=[];d=2
 while d<=M:
  v=1
  while M%d==0:M//=d;v*=d
  if v>1:out.append(v)
  d+=1
 return out
def load_tables(data,manifest):
 tables={}
 assert [d['id'] for d in manifest['datasets']]==['families','crt']
 for d in manifest['datasets']:
  assert d['path']==d['id']+'.jsonl.gz' and d['csv']==d['id']+'.csv.gz'
  raw=gzip.decompress((data/d['path']).read_bytes());cr=gzip.decompress((data/d['csv']).read_bytes());assert sha(raw)==d['sha256'] and sha(cr)==d['csv_sha256']
  rows=[json.loads(l) for l in raw.splitlines()];assert len(rows)==d['rows'];assert len({r['record_id'] for r in rows})==len(rows)
  cs=list(csv.DictReader(io.StringIO(cr.decode())));assert len(cs)==len(rows)
  for r,c in zip(rows,cs):
   assert list(r)==sorted(r) # canonical JSONL storage
   assert set(c)==set(r)==set(d['fields'])
   for k,v in r.items():
    parsed=json.loads(c[k]) if isinstance(v,(list,dict,bool)) or v is None else int(c[k]) if type(v)is int else c[k]
    assert canonical(parsed)==canonical(v),(r['record_id'],k,'CSV mismatch')
  tables[d['id']]=rows
 return tables
def check(data):
 start=time.monotonic();planpath=ROOT/'research/r3-003/plan.json';plan=json.loads(planpath.read_text());assert subprocess.check_output(['git','show',FREEZE+':research/r3-003/plan.json'],cwd=ROOT)==planpath.read_bytes(),'changed frozen plan'
 m=json.loads((data/'manifest.json').read_text());assert m['schema_version']=='r3-003-data-1' and m['complete'] is True and m['plan_sha256']==sha(planpath.read_bytes());assert m['source_hashes'] and set(m['source_hashes'])=={'experiments/r3_003.py','verification/r3_003_checker.py','powersum/r3_additive.py','research/r3-003/plan.json'}
 for p,h in m['source_hashes'].items():assert sha((ROOT/p).read_bytes())==h==sha(subprocess.check_output(['git','show',m['source_sha']+':'+p],cwd=ROOT)),p
 assert sha(canonical({'plan':plan,'sources':m['source_hashes']}))==m['input_hash']
 tables=load_tables(data,m);actual={(r['modulus'],r['m']):r for r in tables['families']};sc={M:list(range(1,core_end(M)+1)) for M in range(2,161)}
 for M in plan['targeted']['moduli']:sc[M]=sorted(set(sc.get(M,[])+plan['targeted']['degrees']))
 cache={};logical={};expected_keys=set();cells=0;comparisons=0;logical_cells=0
 for M,degrees in sorted(sc.items()):
  groups={}
  # Repeated multiplication at every logical m; no eventual-period shortcut.
  for degree,R in direct_images(M,degrees).items():groups.setdefault(tuple(sorted(R)),[]).append(degree)
  for image,ms in groups.items():
   key=(M,ms[0]);expected_keys.add(key);a=actual[key];assert a['equivalent_degrees']==ms and a['image']==list(image)
   f=independent_profile(image,M);cache[M,image]=f
   expected={'record_id':f'R33F-{M}-{ms[0]}','modulus':M,'m':ms[0],'equivalent_degrees':ms,'block':'confirmation' if M in plan['targeted']['confirmation_moduli'] or 129<=M<=160 else 'discovery','domain':'residue_ring','quotient':'ordered','complete':True,'guarantee_kind':'exact_finite_residue_profile','implementation_sha':m['source_sha'],'input_hash':m['input_hash'],**f}
   assert canonical(a)==canonical(expected),key
   n=sum(map(len,f['sets_before_tau_all']));cells+=n;logical_cells+=n*len(ms);comparisons+=sum(k//2 for k in range(f['tau_all']))
   for degree in ms:logical[M,degree]=a
 assert set(actual)==expected_keys and len(actual)==len(tables['families'])
 crt=[]
 for M,degrees in sorted(sc.items()):
  fs=prime_powers(M)
  if len(fs)<2:continue
  for degree in degrees:
   cs=[]
   for v in fs:
    image=tuple(sorted(direct_images(v,[degree])[degree]));key=(v,image)
    if key not in cache:cache[key]=independent_profile(image,v)
    f=cache[key];cs.append({'modulus':v,'image':list(image),'tau_plus':f['tau_plus'],'tau_exists':f['tau_exists'],'tau_all':f['tau_all'],'frontier':f['frontier']})
   a=logical[M,degree];T=max(c['tau_plus'] for c in cs);front=[max(c['frontier'][p] if p<len(c['frontier']) else 0 for c in cs) for p in range(T+1)];assert front==a['frontier']
   # Verify exact image CRT inverse, not only cardinalities or thresholds.
   assert all(all(x%v in cs[i]['image'] for i,v in enumerate(fs))==(x in a['image']) for x in range(M))
   crt.append({'record_id':f'R33C-{M}-{degree}','modulus':M,'m':degree,'family_id':a['record_id'],'components':cs,'component_max_exists':max(c['tau_exists'] for c in cs),'product_exists':a['tau_exists'],'intersection_frontier':front,'h01_holds':a['tau_exists']==max(c['tau_exists'] for c in cs)})
 assert canonical(tables['crt'])==canonical(crt)
 counts={'primary_rows':len(actual)+len(crt),'logical_exponent_conditions':sum(map(len,sc.values())),'exact_image_representatives':len(actual),'exact_signed_cells_stored':cells,'crt_conditions':len(crt)}
 for k,v in counts.items():assert m[k]==v,(k,v)
 assert counts['primary_rows']<=50000
 return {'status':'PASS','arithmetic':'repeated multiplication for all logical degrees; set DP and carry-free integer convolution; complete exact set/frontier comparison','counts':counts,'logical_signed_cells_represented':logical_cells,'representative_adjacent_comparisons':comparisons,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'wall_seconds':time.monotonic()-start}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=ROOT/'datasets/r3-003');a=ap.parse_args();resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));print(json.dumps(check(a.data)))
