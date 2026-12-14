"""Finite third-path geometry checks, proof dependencies and declared observations."""
import gzip,itertools,json,math,sys
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
def positive(k):
 A={(0,0)};G=[(0,0),(1,0),(0,1),(-1,-1)]
 for _ in range(k):A={(u+x,v+y) for u,v in A for x,y in G}
 return A
def check():
 G=[positive(k) for k in range(5)];cases=0
 for p in range(5):
  for q in range(5):
   actual={(u-x,v-y) for u,v in G[p] for x,y in G[q]};box=2*(p+q)
   declared={(u,v) for u in range(-box,box+1) for v in range(-box,box+1) if max(u+v,u-2*v,v-2*u)<=p+2*q and max(-u-v,2*v-u,2*u-v)<=2*p+q};assert actual==declared
   assert len(actual)==1+3*(p+q)*(p+q+1)//2+3*p*q
   for u,v in actual:
    d=sorted([u,v,0]);A=d[2]-d[1];B=d[1]-d[0];t=-d[1] if A<=p and B<=q else p-d[2] if A>p else -d[0]-q;c=[u+t,v+t,t];assert sum(max(x,0) for x in c)<=p and sum(max(-x,0) for x in c)<=q
   cases+=1
 rows=[json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-004/families.jsonl.gz').read_bytes()).splitlines()];prime=[r for r in rows if r['prime_class']];vertex_cases=0
 for r in prime:
  a,b,P,T=r['a'],r['b'],r['modulus'],r['tau_plus'];assert a>b>0 and a*a+a*b+b*b==P and (a-b)%3
  assert r['geometry_frontier']==r['candidate_frontier']==r['frontier'];assert r['tau_exists']==(2*T+2)//3 and r['tau_all']==T
  assert r['optimal_splits']==[[p,r['tau_exists']-p] for p in range(T-r['tau_exists'],2*r['tau_exists']-T+1)]
  for c,d in [(F(2,3),F(1,3)),(F(1,3),F(2,3)),(F(1,3),F(-1,3))]:
   u=c*a+d*b;v=-c*b+d*(a+b);vals=[u+v,u-2*v,v-2*u];assert max(abs(x) for x in vals)==a+b and (u.denominator>1 or v.denominator>1);vertex_cases+=1
  # Known easy formula is a different target; check its quantifier inequality.
  assert r['easy_measured']==r['known_easy']<=r['tau_exists']<=T
 byid={r['record_id']:r for r in prime};windows=0
 for l in gzip.decompress((ROOT/'datasets/r3-004/signed.jsonl.gz').read_bytes()).splitlines():
  s=json.loads(l)
  if s['family_id'] not in byid:continue
  r=byid[s['family_id']];k=s['k'];unreduced=1+3*k*(k+1)//2+3*s['p']*s['q'];assert (s['residue_count']==unreduced)==(3*k<2*r['a']+r['b']);windows+=1
 reg=json.loads((ROOT/'research/r3-004/result-registry.json').read_text());known=set(reg['imported_ids']);pending={x['id']:set(x['dependencies']) for x in reg['nodes']}
 assert len(pending)==len(reg['nodes']) and not known.intersection(pending),'duplicate ID'
 while pending:
  ready=[k for k,v in pending.items() if v<=known];assert ready,'cycle or unknown dependency'
  for k in ready:known.add(k);del pending[k]
 from experiments.analyze_r3_004 import analyze
 for block,name in [('discovery','discovery'),('confirmation','confirmation'),('observed_comparison','comparison')]:assert json.loads((ROOT/f'research/r3-004/{name}-observations.json').read_text())==analyze(block)
 return {'status':'PASS','integer_region_third_path_cases':cases,'prime_geometry_cases':len(prime),'rational_vertex_cases':vertex_cases,'exact_collision_window_cells':windows,'local_proofs':len(reg['nodes']),'scope':'finite geometry/typing/proof auxiliaries; ordinary proof and infinite claim are separate'}
if __name__=='__main__':print(json.dumps(check()))
