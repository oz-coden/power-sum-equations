import gzip,json,math,hashlib
from collections import defaultdict,Counter
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'datasets/r3-002'
def read(name):return [json.loads(l) for l in gzip.decompress((out/(name+'.jsonl.gz')).read_bytes()).splitlines()]
rows=read('signed-main')+read('signed-scout');sats=read('saturation-main');pool=read('profiles');ps={(r['m'],r['modulus']):r for r in pool};ts={(r['m'],r['modulus']):r for r in sats}
import argparse
ap=argparse.ArgumentParser();ap.add_argument('--block',choices=['discovery','confirmation'],required=True);args=ap.parse_args()
block=args.block;selected=[r for r in rows if r['block']==block];groups=defaultdict(list)
for r in selected:groups[r['m'],r['modulus'],r['k']].append(r)
balanced=[];decreases=[];mixed_monotone=[];equal=[]
for key,rs in groups.items():
 m,M,k=key;rs.sort(key=lambda r:r['p']);bal=rs[k//2];mx=max(int(r['residue_count']) for r in rs)
 if int(bal['residue_count'])<mx:balanced.append({'m':m,'M':M,'k':k,'balanced':bal,'larger':[r for r in rs if int(r['residue_count'])==mx]})
 for r in rs:
  if r['delta']<0:decreases.append(r)
  if r['same_density_different_set']:equal.append(r)
 half=[r for r in rs if r['p']<=k//2]
 for a,b in zip(half,half[1:]):
  if int(b['residue_count'])<int(a['residue_count']):mixed_monotone.append([a,b])
key=lambda r:(r['M'],r['m'],r.get('k',0),r.get('p',0));balanced.sort(key=key);decreases.sort(key=lambda r:(r['modulus'],r['m'],r['k'],r['p']))
crt=[]
for r in sats:
 M=r['modulus'];n=M;f=[];p=2
 while p*p<=n:
  z=1
  while n%p==0:z*=p;n//=p
  if z>1:f.append(z)
  p+=1
 if n>1:f.append(n)
 if len(f)<2 or r['block']!=block:continue
 components=[ts[r['m'],v] for v in f]
 expected={k:max(s[k] for s in components) for k in ['tau_plus','tau_exists','tau_all']}
 if any(r[k]!=expected[k] for k in expected):crt.append({'row':r,'components':components,'component_maxima':expected})
coset=[];p06=[];p05=[]
for r in sats:
 if r['block']!=block:continue
 m,M=r['m'],r['modulus'];profile=ps[m,M];R=set(profile['residues'])
 for B in range(2,M+1):
  if M%B==0 and R=={0}|set(range(1,M,B)):
   h=M//B;expected=(B,max(2,B-1),B) if h>1 else (B-1,)*3
   coset.append({'m':m,'M':M,'B':B,'h':h,'observed':[r['tau_plus'],r['tau_exists'],r['tau_all']],'expected':expected});assert tuple(coset[-1]['observed'])==expected
   break
 n=M;a=0
 while n%3==0:n//=3;a+=1
 if n==1 and a>=2 and m%2==0 and m%3:
  nonunits={x for x in R if x%3==0};BB={(x+y)%M for x in nonunits for y in nonunits};sr=next(s for s in selected if s['m']==m and s['modulus']==M and s['p']==2 and s['q']==0)
  p06.append({'m':m,'M':M,'a':a,'m_less_a':m<a,'nonunit_image':sorted(nonunits),'nonunit_double':sorted(BB),'pure2':int(sr['residue_count']),'predicted':2*3**(a-1)+len(BB)});assert p06[-1]['pure2']==p06[-1]['predicted'];assert (r['tau_plus'],r['tau_exists'],r['tau_all'])==(3,2,3)
 if M>=4 and M&(M-1)==0 and m%2==0:
  mixed=next(s for s in selected if s['m']==m and s['modulus']==M and s['p']==1 and s['q']==1)
  if mixed['delta']!=M//4-1:p05.append({'m':m,'M':M,'observed':mixed['delta'],'square_formula':M//4-1,'record':mixed['record_id']})
report={'block':block+'_only','data_manifest_sha256':hashlib.sha256((out/'manifest.json').read_bytes()).hexdigest(),'selected_signed_rows':len(selected),'balanced_failures':len(balanced),'balanced_first':balanced[:3],'negative_delta_rows':len(decreases),'decrease_first':decreases[:3],'toward_balance_decreases':len(mixed_monotone),'equal_density_different_set_rows':len(equal),'crt_component_max_counterexamples':crt,'coset_cases':len(coset),'coset_examples':coset[:8],'p06_cases':p06,'p05_generalization_failures':p05[:10],'counts_by_delta':dict(Counter(r['delta'] for r in selected))}
p=root/('research/r3-002/'+block+'-observations.json');p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['balanced_first','decrease_first','p06_cases','counts_by_delta']}));print('FIRST_BALANCED',json.dumps(balanced[:1]));print('FIRST_DECREASE',json.dumps(decreases[:1]));print('P06_nonunit_examples',json.dumps([r for r in p06 if r['m_less_a']]))
