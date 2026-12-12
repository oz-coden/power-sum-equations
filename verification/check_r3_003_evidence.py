"""Source-bound R3-003 evidence integrity; arithmetic remains a separate stage."""
import gzip,hashlib,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'verification/evidence/r3-003'
SOURCES=['experiments/r3_003.py','experiments/analyze_r3_003.py','verification/r3_003_checker.py','verification/r3_003_research.py','verification/test_r3_003.py','verification/r3_003_preservation.py','verification/r3_002_evidence_consistency.py','verification/run_r3_003.py','verification/browser_r3_003.py','verification/check_r3_003_evidence.py','research/r3-003/plan.json','research/r3-003/mathematics.md','research/r3-003/logic.json','research/r3-003/result-registry.json','research/r3-003/findings.json','research/r3-003/discovery-observations.json','research/r3-003/confirmation-observations.json','research/r3-003/presets.json','research/r3-003/reproduce_counterexample.py','research/r3-003/evaluation-overlay.json','analysis/r3-003-tours.html']
def check():
 def sha(b):return hashlib.sha256(b).hexdigest()
 m=json.loads((E/'manifest.json').read_text());head=m['source_sha'];assert subprocess.check_output(['git','rev-parse',head+'^{tree}'],cwd=ROOT,text=True).strip()==m['source_tree'];assert set(m['source_hashes'])==set(SOURCES)
 for p,h in m['source_hashes'].items():assert sha((ROOT/p).read_bytes())==h==sha(subprocess.check_output(['git','show',head+':'+p],cwd=ROOT)),p
 expected={str(p.relative_to(ROOT)) for p in (ROOT/'datasets/r3-003').iterdir() if p.is_file()};assert set(m['data_hashes'])==expected
 for p,h in m['data_hashes'].items():assert sha((ROOT/p).read_bytes())==h,p
 assert set(m['artifacts'])=={'self-verification.json.gz','browser.json.gz','browser-exports.zip','counterexample-window.png'}
 for p,v in m['artifacts'].items():
  b=(E/p).read_bytes();assert len(b)==v['bytes'] and sha(b)==v['sha256']
 r=json.loads(gzip.decompress((E/'self-verification.json.gz').read_bytes()));b=json.loads(gzip.decompress((E/'browser.json.gz').read_bytes()));assert r['status']=='PASS' and r['head_sha']==head and r['tree']==m['source_tree'] and len(r['checks'])==r['added_stages']==6 and r['legacy_stages']==55
 for c in r['checks']:
  if 'status'in c['result']:assert c['result']['status']=='PASS'
 assert r['checks'][0]['result']['counts']=={'primary_rows':3677,'logical_exponent_conditions':5596,'exact_image_representatives':1134,'exact_signed_cells_stored':269135,'crt_conditions':2543}
 assert r['checks'][1]['result']['H08_counterexample_representatives']==29 and r['checks'][1]['result']['minimum_H08_pair_modulus_degree']==[37,12]
 assert b['status']=='PASS' and b['head_sha']==head and b['real_http'] and not b['page_errors'] and len(b['views'])==4
 ps=json.loads((ROOT/'research/r3-003/presets.json').read_text());man=json.loads((ROOT/'datasets/r3-002/manifest.json').read_text());tables={d['id']:{r['record_id']:r for r in [json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-002'/d['path']).read_bytes()).splitlines()]} for d in man['datasets']}
 with zipfile.ZipFile(E/'browser-exports.zip') as z:
  assert z.testzip() is None and len(z.namelist())==8
  total=0
  for p,v in zip(ps,b['views']):
   assert v['id']==p['id'] and v['rows']==p['expected_rows'] and v['exact_export'] and v['restore'] and v['profile_subject'];rs=[json.loads(l) for l in z.read(p['id']+'.jsonl').splitlines()];expected={rid:tables[p['view']['dataset']][rid] for rid in p['expected_ids']};assert len(rs)==len(expected) and {r['record_id']:r for r in rs}==expected
   saved=json.loads(z.read(p['id']+'-observation.json'));assert saved['view']==p['view'] and saved['experiment_validation']['status']=='PASS' and set(saved['record_ids'])==set(expected);total+=len(rs)
 assert total==213
 return {'status':'PASS','source_sha':head,'source_bindings':len(SOURCES),'exact_browser_export_rows':total,'artifacts':4,'scope':'evidence source/hash/summary/export consistency; arithmetic and legacy regressions separately checked','assessment':'implementation-owner evidence, not independent audit'}
if __name__=='__main__':print(json.dumps(check()))
