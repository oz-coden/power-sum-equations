"""Proof auxiliaries, local DAG, observations and prime-power frontiers."""
import collections,gzip,hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
def check():
 from experiments.r3_005 import intersection,monotonicity_certificate
 from experiments.analyze_r3_005 import analyze
 reg=json.loads((ROOT/'research/r3-005/result-registry.json').read_text());known=set(reg['imported_ids']);pending={r['id']:set(r['dependencies']) for r in reg['nodes']}
 assert len(pending)==len(reg['nodes']) and not known.intersection(pending),'duplicate ID'
 while pending:
  ready=[k for k,v in pending.items() if v<=known];assert ready,'cycle or unknown dependency'
  for k in ready:known.add(k);del pending[k]
 for b in ['discovery','confirmation','comparison']:assert analyze(b)==json.loads((ROOT/f'research/r3-005/{b}-observations.json').read_text())
 F=[json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-005/families.jsonl.gz').read_bytes()).splitlines()];S=[json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-005/collisions.jsonl.gz').read_bytes()).splitlines()];byid={f['record_id']:f for f in F};values={(r['family_id'],r['k'],r['p']):r['image_count'] for r in S};certs=0
 for r in S:
  f=byid[r['family_id']];T=f['T'];assert T==f['a']+f['b']-1 and f['E']==(2*T+2)//3 and f['U']==T
  assert r['full']==(r['k']+min(r['p'],r['q'])>=T)
 for f in F:
  for k in f['ks']:
   cert=monotonicity_certificate(f['a'],f['b'],k);g=[values[f['record_id'],k,min(p,k-p)] for p in range(k+1)]
   assert cert['holds']==all(g[p]<=g[p+1] for p in range(k//2))
   for p,d in zip(cert['critical_p'],cert['differences']):assert d==g[p+1]-g[p]
   certs+=1
 front=json.loads((ROOT/'research/r3-005/prime-power-frontiers.json').read_text())
 for f in front:
  R={pow(x,f['m'],f['M']) for x in range(f['M'])};pos=[{0}]
  for _ in range(f['T']):pos.append({(x+r)%f['M'] for x in pos[-1] for r in R})
  actual=[]
  for p in range(f['T']+1):
   cur=pos[p];q=0
   while len(cur)<f['M']:cur={(x-r)%f['M'] for x in cur for r in R};q+=1
   actual.append(q)
  assert actual==f['frontier']
 sm=json.loads((ROOT/'research/r3-005/symbolic-study.json').read_text());assert sm['status']=='UNRESOLVED'
 for r in sm['results']:assert r['answer']=='unknown' and r['reason']=='timeout' and hashlib.sha256((ROOT/'research/r3-005'/r['model_file']).read_bytes()).hexdigest()==r['model_sha256']
 return {'status':'PASS','ordinary_proofs':len(reg['nodes']),'fixed_k_certificates':certs,'prime_power_complete_frontiers':len(front),'SMT_attempts':2,'SMT_proofs':0,'scope':'finite auxiliaries and artifact consistency; ordinary proof and new independent review separate'}
if __name__=='__main__':print(json.dumps(check()))
