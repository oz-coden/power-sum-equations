"""Independent R3-005 checker: inverse-basis points and modular set DP.

No producer import. Intersections are counted by membership, not compositions.
"""
import argparse,collections,csv,gzip,hashlib,io,json,math,pathlib,resource,subprocess,time
ROOT=pathlib.Path(__file__).resolve().parents[1];FREEZE='b647b0964b012d2ee414df4fd8dddec835f895eb';csv.field_size_limit(50000000)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def ceildiv(n,d):return -((-n)//d)
def forms(u,v):return (u+v,u-2*v,v-2*u)
def coordinate_points(M,a,b,t):
 # Every coset starts at(r,0). Inverse basis bounds cover the whole box[-2t,2t]^2.
 C=2*t;out=[];W=[(a,-b),(b,a+b),(a+b,a)]
 for r in range(M):
  for al in range(ceildiv(-(a+b)*(C+r)-b*C,M),((a+b)*(C-r)+b*C)//M+1):
   for be in range(ceildiv(-b*(C+r)-a*C,M),(b*(C-r)+a*C)//M+1):
    u=r+a*al+b*be;v=-b*al+(a+b)*be;ls=forms(u,v);hp=max(ls);hm=-min(ls)
    if max(hp,hm)>3*t:continue
    vals=[forms(u+x,v+y) for x,y in W];shape=[]
    for idx in [(0,),(0,2),(1,2)]:
     allv=[ls,*[vals[i] for i in idx]];shape.extend([max(max(x) for x in allv),-min(min(x) for x in allv)])
    out.append((hp,hm,r,u,v,*shape))
 assert len(out)==9*t*t+3*t+1 and len({(r[3],r[4]) for r in out})==len(out)
 return out

def calculate(M,m):
 start=time.monotonic();R={pow(x,m,M) for x in range(M)};assert len(R)==4
 pairs=[(a,b) for b in range(1,math.isqrt(M)+1) for a in range(b+1,math.isqrt(M)+1) if a*a+a*b+b*b==M and math.gcd(b,M)==1];assert len(pairs)==1;a,b=pairs[0];z=next(z for z in R if b*z%M==a);assert (z*z+z+1)%M==0
 pos={0};T=0
 while len(pos)<M:pos={(x+r)%M for x in pos for r in R};T+=1;assert T<M
 first=ceildiv(2*a+b,3);row=[{0}];E=U=None;selected={0,max(0,first-1),T};points=coordinate_points(M,a,b,a+b-1);results=[];summaries=[];topology=[]
 for k in range(T+1):
  if k:
   prev=row;row=[{(x-r)%M for x in prev[0] for r in R}]+[{(x+r)%M for x in prev[p-1] for r in R} for p in range(1,k+1)]
  if E is None and any(len(s)==M for s in row):E=k;selected.add(k)
  if U is None and all(len(s)==M for s in row):U=k
  if k not in selected and not first<=k<T:continue
  half=k//2;diff=[[0]*(half+2) for _ in range(M)];overlap=[[0]*(half+2) for _ in range(3)]
  diagnostic=k in [first,T-1];Dsets={p:set() for p in {0,half}} if diagnostic else {}
  for hp,hm,r,u,v,*sh in points:
   lo=max(0,hm-k);hi=min(half,2*k-hp)
   if lo<=hi:
    diff[r][lo]+=1;diff[r][hi+1]-=1
    if diagnostic:
     for p in Dsets:
      if lo<=p<=hi:Dsets[p].add((u,v))
   for j in range(3):
    lo=max(0,sh[2*j+1]-k);hi=min(half,2*k-sh[2*j])
    if lo<=hi:overlap[j][lo]+=1;overlap[j][hi+1]-=1
  counts=[[] for _ in range(half+1)];hist=[collections.Counter() for _ in counts]
  for r,delta in enumerate(diff):
   c=0
   for p in range(half+1):c+=delta[p];counts[p].append(c);hist[p][c]+=1
  ovs=[]
  for d in overlap:
   c=0;cur=[]
   for p in range(half+1):c+=d[p];cur.append(c)
   ovs.append(cur)
  gs=list(map(len,row));summaries.append({'k':k,'g':gs})
  for p in range(half+1):
   h=hist[p];assert max(h)<=3;bits=format(sum(1<<r for r in row[p]),'x');assert {r for r,c in enumerate(counts[p]) if c}==row[p]
   V=sum(t*n for t,n in h.items());pair=sum(t*(t-1)//2*n for t,n in h.items());tri=h[3];es=[ovs[0][p]]*3;fs=[ovs[1][p],ovs[2][p]];assert pair==sum(es) and tri==sum(fs)
   results.append({'p':p,'q':k-p,'k':k,'points':V,'image_count':len(row[p]),'excess':V-len(row[p]),'pair_count':pair,'triple_count':tri,'histogram':[h[t] for t in range(4)],'fibers_0123':''.join(map(str,counts[p])),'residues_hex':bits,'edge_overlaps':es,'triangle_overlaps':fs,'full':len(row[p])==M})
  for p,D in Dsets.items():
   fibers=collections.defaultdict(set)
   for u,v in D:fibers[(u+z*v)%M].add((u,v))
   vectors=[(a,-b),(b,a+b),(a+b,a)];directions=vectors+[(-u,-v) for u,v in vectors];components=0;maximum=0
   for A in fibers.values():
    maximum=max(maximum,len(A));unseen=set(A)
    while unseen:
     components+=1;stack=[unseen.pop()]
     while stack:
      u,v=stack.pop()
      for dx,dy in directions:
       w=(u+dx,v+dy)
       if w in unseen:unseen.remove(w);stack.append(w)
   assert components==len(fibers) and maximum<=3
   topology.append({'k':k,'p':p,'q':k-p,'components':components,'image_count':len(fibers),'maximum_fiber':maximum,'connected':True})
 return {'M':M,'m':m,'a':a,'b':b,'z':z,'R':sorted(R),'T':T,'E':E,'U':U,'first_collision':first,'ks':sorted({r['k'] for r in results}),'rows':results,'g':summaries,'topology':topology,'seconds':time.monotonic()-start,'point_pool':len(points)}

def check(data):
 start=time.monotonic();planbytes=(ROOT/'research/r3-005/plan.json').read_bytes();assert planbytes==subprocess.check_output(['git','show',FREEZE+':research/r3-005/plan.json'],cwd=ROOT);plan=json.loads(planbytes);man=json.loads((data/'manifest.json').read_text());assert man['complete'] is True and man['schema_version']=='r3-005-data-1' and man['plan_sha256']==sha(planbytes)
 assert set(man['source_hashes'])=={'experiments/r3_005.py','verification/r3_005_checker.py','research/r3-005/plan.json','research/r3-005/mathematics.md'}
 assert man['coverage']=='predeclared critical k, every half split; reflection exact; omitted k already proved and boundary checked; no global integer-solvability assertion'
 assert set(man)=={'schema_version','source_sha','source_hashes','input_hash','plan_sha256','datasets','primary_rows','families','complete','coverage'}
 historical=man['source_sha']=='01f2fd0499f8019965b5ae1948378abe61e5d1eb'
 if historical:
  assert (data/'manifest.json').read_bytes()==subprocess.check_output(['git','show','7e71cd513602f7ad62f08b4097acfd601d88c39f:datasets/r3-005/manifest.json'],cwd=ROOT)
 else:
  assert man['source_sha']==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 for p,h in man['source_hashes'].items():
  assert h==sha(subprocess.check_output(['git','show',man['source_sha']+':'+p],cwd=ROOT))
  if not historical or p!='verification/r3_005_checker.py':assert sha((ROOT/p).read_bytes())==h
 assert man['input_hash']==sha(canonical({'plan':plan,'sources':man['source_hashes']}));tables={};assert [d['id'] for d in man['datasets']]==['families','collisions']
 for d in man['datasets']:
  assert d['path']==d['id']+'.jsonl.gz' and d['csv']==d['id']+'.csv.gz';raw=gzip.decompress((data/d['path']).read_bytes());cr=gzip.decompress((data/d['csv']).read_bytes());assert sha(raw)==d['sha256'] and sha(cr)==d['csv_sha256'];rows=[json.loads(l) for l in raw.splitlines()];cs=list(csv.DictReader(io.StringIO(cr.decode())));assert len(rows)==len(cs)==d['rows'] and len({r['record_id'] for r in rows})==len(rows)
  for r,c in zip(rows,cs):
   assert set(r)==set(c)==set(d['fields'])
   for k,v in r.items():
    vv=json.loads(c[k]) if isinstance(v,(list,dict,bool)) or v is None else int(c[k]) if type(v)is int else c[k];assert canonical(vv)==canonical(v)
  tables[d['id']]={r['record_id']:r for r in rows}
 expected=[(M,(M-1)//3,'discovery' if M<1250 else 'confirmation') for M in range(1001,1501) if M%3==1 and all(M%d for d in range(2,math.isqrt(M)+1))]+[(r['M'],r['m'],'comparison') for r in plan['comparisons']];seen=set();seenrows=set();totalpoints=classes=pairs=excess=comparisons=0;topology=[];failures=[];nonconcave=[]
 for M,m,block in expected:
  r=calculate(M,m);rid=f'R35F-{M}-{m}';seen.add(rid);f={k:r[k] for k in ['M','m','a','b','z','R','T','E','U','first_collision','ks']};f.update(record_id=rid,block=block,norm_T=r['a']+r['b']-1,signed_rows=len(r['rows']),prime_class=all(M%d for d in range(2,math.isqrt(M)+1)),complete=True,implementation_sha=man['source_sha'],input_hash=man['input_hash']);assert canonical(f)==canonical(tables['families'][rid]),rid
  for rr in r['rows']:
   sid=f"R35S-{M}-{m}-{rr['p']}-{rr['q']}";seenrows.add(sid);e={**rr,'record_id':sid,'family_id':rid,'M':M,'m':m,'block':block,'complete':True,'implementation_sha':man['source_sha'],'input_hash':man['input_hash']};assert canonical(e)==canonical(tables['collisions'][sid]),sid;totalpoints+=rr['points'];classes+=rr['image_count'];pairs+=rr['pair_count'];excess+=rr['excess']
  for s in r['g']:
   g=s['g'];k=s['k'];comparisons+=k//2
   if any(g[p]>g[p+1] for p in range(k//2)):failures.append([rid,k,'monotonic'])
   if g[k//2]<max(g):failures.append([rid,k,'balanced'])
   if min(g)<g[0]:failures.append([rid,k,'nondecrease'])
   if any(g[p+2]-2*g[p+1]+g[p]>0 for p in range(k-1)):nonconcave.append([rid,k])
  topology.extend([{'family_id':rid,**t} for t in r['topology']])
 assert seen==set(tables['families']) and seenrows==set(tables['collisions']) and man['families']==len(seen) and man['primary_rows']==len(seen)+len(seenrows)<=50000
 return {'status':'PASS','families':len(seen),'prime_families':len(expected)-len(plan['comparisons']),'split_rows':len(seenrows),'primary_rows':man['primary_rows'],'integer_points_in_rows':totalpoints,'residue_classes_in_rows':classes,'collision_pairs':pairs,'collision_excess':excess,'adjacent_comparisons':comparisons,'failures':failures,'nonconcave_cells':nonconcave,'topology_checks':len(topology),'seconds':time.monotonic()-start,'rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'scope':'separate finite arithmetic paths; ordinary proof and independent review separate'}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--data',type=pathlib.Path,default=ROOT/'datasets/r3-005');a=ap.parse_args();resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));print(json.dumps(check(a.data)))
