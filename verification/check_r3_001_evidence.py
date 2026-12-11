"""Check committed execution evidence without relabelling it as a final-head run."""
import gzip,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def check():
 base=ROOT/'verification/evidence/r3-001';m=json.loads((base/'execution-manifest.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest();binding={k:v for k,v in m.items() if k not in ['artifacts','counts','final_head_policy','input_hash']};assert sha(json.dumps(binding,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())==m['input_hash'];assert subprocess.check_output(['git','rev-parse',m['execution_source_sha']+'^{tree}'],cwd=ROOT,text=True).strip()==m['execution_source_tree']
 for p,h in m['source_hashes'].items():
  original=subprocess.check_output(['git','show',m['execution_source_sha']+':'+p],cwd=ROOT);assert sha(original)==h
  from verification.r3_response_sources import check_current
  check_current(ROOT,p,original)
 for p,h in m['data_hashes'].items():assert sha((ROOT/p).read_bytes())==h
 for name,e in m['artifacts'].items():
  assert Path(name).name==name;b=(base/name).read_bytes();assert len(b)==e['bytes'] and sha(b)==e['sha256']
  if name.endswith('.gz'):
   raw=gzip.decompress(b);assert len(raw)==e['uncompressed_bytes'] and sha(raw)==e['uncompressed_sha256'];r=json.loads(raw);assert r['status']=='PASS'
   if name=='self-verification.json.gz':assert r['head_sha']==m['execution_source_sha'] and r['legacy_stages']+r['added_stages']==47
 return {'status':'PASS','artifacts':len(m['artifacts']),'source_bindings':len(m['source_hashes']),'execution_source_sha':m['execution_source_sha'],'formal_generation_source_sha':m['formal_generation_source_sha'],'scope':'saved execution source, not a substitute for final-head CI'}
if __name__=='__main__':print(json.dumps(check()))
