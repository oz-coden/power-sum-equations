"""Validate the corrected-source execution receipt without relabelling it as final CI."""
import gzip,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def check(root=ROOT):
 base=root/'verification/evidence/r3-001-response';m=json.loads((base/'manifest.json').read_text());digest=lambda b:hashlib.sha256(b).hexdigest();source=m['execution_source_sha'];binding={k:v for k,v in m.items() if k not in ['artifacts','counts','input_hash','scope']};assert digest(json.dumps(binding,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())==m['input_hash'];assert source=='8c91cfc8eeca49be1123aff28df26f092d4c7e05';assert subprocess.check_output(['git','rev-parse',source+'^{tree}'],cwd=root,text=True).strip()==m['execution_source_tree']
 for p,h in m['source_hashes'].items():assert digest((root/p).read_bytes())==h==digest(subprocess.check_output(['git','show',source+':'+p],cwd=root))
 for p,h in m['data_hashes'].items():assert digest((root/p).read_bytes())==h
 parsed={}
 for name,e in m['artifacts'].items():
  assert Path(name).name==name;b=(base/name).read_bytes();assert len(b)==e['bytes'] and digest(b)==e['sha256']
  if name.endswith('.gz'):
   raw=gzip.decompress(b);assert len(raw)==e['uncompressed_bytes'] and digest(raw)==e['uncompressed_sha256'];parsed[name]=json.loads(raw)
 for key,field in [('integrated.json.gz','head_sha'),('normal-browser.json.gz','source_head'),('semantic-browser.json.gz','head'),('old-boundary.json.gz','head_sha'),('r4-browser.json.gz','source_head')]:
  value=parsed[key];assert value['status']=='PASS' and value[field]==source
 assert parsed['old-tours.json.gz']['status']=='PASS'
 suite=parsed['integrated.json.gz'];assert suite['legacy_stages']+suite['added_stages']==50
 browser=parsed['semantic-browser.json.gz'];assert len(browser['mutations'])==42 and all(r['rejected'] and r['old_snapshot_cleared'] and r['direct_exports_blocked'] and r['normal_reload_recovers'] for r in browser['mutations']);assert browser['old_response_discarded'] and browser['post_barrier_profile_requests']==0
 normal=parsed['normal-browser.json.gz'];assert normal['views']==8 and normal['exported_rows']==1515 and sum(r['plotted'] for r in normal['presets'])==1503
 assert len(parsed['exports.json.gz'])==24 and len(parsed['fixture-index.json.gz'])==42
 return {'status':'PASS','execution_source':source,'source_bindings':len(m['source_hashes']),'artifacts':len(m['artifacts']),'scope':'saved corrected-source execution; final-head CI is separate'}
if __name__=='__main__':print(json.dumps(check()))
