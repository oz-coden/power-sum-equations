"""Finite auxiliaries and immutable-source/logic checks for the new ordinary proofs."""
import csv,gzip,hashlib,json,math,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def rows():return [json.loads(x) for x in gzip.decompress((ROOT/'datasets/r3-003/families.jsonl.gz').read_bytes()).splitlines()]
def check():
 rs=rows();logical={(r['modulus'],m):r for r in rs for m in r['equivalent_degrees']};fail=[r for r in rs if r['tau_plus']-r['tau_exists']>1];assert min((r['modulus'],r['m']) for r in fail)==(37,12)
 assert all(r['tau_plus']-r['tau_exists']<=1 for (M,m),r in logical.items() if M<37 or M==37 and m<12)
 checked=[];gapcrt=0;sym=0;conversion=0
 for r in rs:
  M=r['modulus'];R=set(r['image']);T=r['tau_plus'];E=r['tau_exists'];U=r['tau_all']
  if {(-x)%M for x in R}==R:
   assert T==E==U;sym+=1
   for ss in r['sets_before_tau_all']:assert len(set(ss))==1
  if any((z*z+z+1)%M==0 for z in R):assert 2*T<=3*E;conversion+=1
  # Independent recognition of prime powers for theorem-specialization checks.
  pp=[]
  for ell in range(2,M+1):
   if all(ell%d for d in range(2,math.isqrt(ell)+1)):
    a=0;n=M
    while n%ell==0:n//=ell;a+=1
    if n==1:pp=[ell,a];break
  if pp and pp[0]>2:
   ell,a=pp
   for m in r['equivalent_degrees']:
    if m%(ell-1)==0:
     v=0;n=m
     while n%ell==0:n//=ell;v+=1
     s=v+1;assert m>s
     expected=(M-1,)*3 if a<=s else (ell**s,ell**s-1,ell**s)
     assert (T,E,U)==expected;checked.append([ell,a,m,r['record_id']])
 crt=[json.loads(x) for x in gzip.decompress((ROOT/'datasets/r3-003/crt.jsonl.gz').read_bytes()).splitlines()]
 byimage={(r['modulus'],tuple(r['image'])):r for r in rs};product_cells=0
 for c in crt:
  target=logical[c['modulus'],c['m']]
  for k,sets in enumerate(target['sets_before_tau_all']):
   for p,v in enumerate(sets):
    predicted=1
    for component in c['components']:
     r=byimage[component['modulus'],tuple(component['image'])];predicted*=r['modulus'] if k>=r['tau_all'] else int(r['sets_before_tau_all'][k][p],16).bit_count()
    assert predicted==int(v,16).bit_count();product_cells+=1
  if all(x['tau_plus']-x['tau_exists']<=1 for x in c['components']):assert logical[c['modulus'],c['m']]['tau_plus']-c['product_exists']<=1;gapcrt+=1
 summary=list(csv.DictReader((ROOT/'datasets/r3-003/family-summary.csv').open()));assert len(summary)==len(rs)
 for r,c in zip(rs,summary):
  assert c['record_id']==r['record_id'] and int(c['modulus'])==r['modulus'] and int(c['m'])==r['m'] and c['block']==r['block']
  for k,v in {'equivalent_degree_count':len(r['equivalent_degrees']),'image_count':len(r['image']),'tau_plus':r['tau_plus'],'tau_exists':r['tau_exists'],'tau_all':r['tau_all'],'gap':r['tau_plus']-r['tau_exists'],'balanced_failures':len(r['failures']['balanced']),'nondecrease_failures':len(r['failures']['nondecrease']),'monotonic_failures':len(r['failures']['monotonic'])}.items():assert int(c[k])==v
 registry=json.loads((ROOT/'research/r3-003/result-registry.json').read_text());known=set(registry['imported_ids']);pending={n['id']:set(n['dependencies']) for n in registry['nodes']}
 while pending:
  ready=[k for k,v in pending.items() if v<=known];assert ready,'cyclic or unknown dependency'
  for k in ready:known.add(k);del pending[k]
 logic=json.loads((ROOT/'research/r3-003/logic.json').read_text());edges=[(e['from'][0],e['to']) for e in logic['implications']];assert set(edges)=={('R3-003-H01','R3-002-H02a'),('R3-003-H01','R3-002-H02b'),('R3-002-H02b','R3-002-H07'),('R3-002-H02a','R3-002-H01')};assert not any(b=='R3-002-H08' for a,b in edges)
 overlay=json.loads((ROOT/'research/r3-003/evaluation-overlay.json').read_text());assert [r['id'] for r in overlay['entries']]==[f'R3-002-P{i:02}' for i in range(1,8)]
 assert hashlib.sha256((ROOT/overlay['original_registry']).read_bytes()).hexdigest()==hashlib.sha256(subprocess.check_output(['git','show','1a491b6670e018bc2d704bd2d9c70ee73b5738af:'+overlay['original_registry']],cwd=ROOT)).hexdigest()
 for block in ['discovery','confirmation']:
  from experiments.analyze_r3_003 import analyze
  assert json.loads((ROOT/f'research/r3-003/{block}-observations.json').read_text())==analyze(block)
 return {'status':'PASS','prime_power_formula_logical_cases':len(checked),'prime_power_formula_5_7_cases':[x for x in checked if x[0] in [5,7]],'symmetric_representatives':sym,'cube_root_conversion_representatives':conversion,'conditional_gap_CRT_cases':gapcrt,'fixed_split_CRT_cardinality_cells':product_cells,'H08_counterexample_representatives':len(fail),'minimum_H08_pair_modulus_degree':[37,12],'local_nodes':len(registry['nodes']),'scope':'finite auxiliaries, not proof of universal hypotheses; ordinary proofs separately documented'}
if __name__=='__main__':print(json.dumps(check()))
