"""Validate saved committed-source R3-002 evidence and every exported record."""
import csv,gzip,hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'verification/evidence/r3-002'
SOURCES=['powersum/r3_additive.py','experiments/r3_002.py','experiments/analyze_r3_002.py','verification/r3_002_checker.py','verification/r3_002_research.py','verification/r3_002_fixtures.py','verification/r3_002_preservation.py','verification/run_r3_002.py','verification/test_r3_002.py','verification/test_r3_002.cjs','verification/browser_r3_002.py','analysis/r3-002-contracts.js','analysis/r3-002-bootstrap.js','analysis/r3-002.html','analysis/r3-002-tours.html','research/r3-002/plan.json','research/r3-002/hypothesis-freeze.json','research/r3-002/mathematics.md','research/r3-002/valuation-gap.md','research/r3-002/result-registry.json','research/r3-002/findings.json','research/r3-002/presets.json']
def check():
 def digest(b):return hashlib.sha256(b).hexdigest()
 m=json.loads((E/'manifest.json').read_text());head=m['source_head'];assert subprocess.check_output(['git','rev-parse',head+'^{tree}'],cwd=ROOT,text=True).strip()==m['source_tree']
 assert m['accepted_r3_sha']=='5d93bd9f4fa3a280e08a44dbd3dbac0eb9778c1c' and m['accepted_r3_tree']=='991210e8eb87e7548c068f10ac7ac5f3e2375dd1'
 assert set(m['source_hashes'])==set(SOURCES)
 for p,h in m['source_hashes'].items():assert digest((ROOT/p).read_bytes())==h==digest(subprocess.check_output(['git','show',head+':'+p],cwd=ROOT)),p
 expected_data={str(p.relative_to(ROOT)) for p in (ROOT/'datasets/r3-002').glob('*.gz')}|{'datasets/r3-002/manifest.json','datasets/r3-002/execution.json'};assert set(m['data_hashes'])==expected_data and len(expected_data)==12
 for p,h in m['data_hashes'].items():assert digest((ROOT/p).read_bytes())==h,p
 assert set(m['artifacts'])=={'self-verification.json.gz','browser.json.gz','browser-exports.zip','sign-plane.png'}
 for name,info in m['artifacts'].items():
  b=(E/name).read_bytes();assert len(b)==info['bytes'] and digest(b)==info['sha256'],name
 report=json.loads(gzip.decompress((E/'self-verification.json.gz').read_bytes()));browser=json.loads(gzip.decompress((E/'browser.json.gz').read_bytes()));assert report['status']=='PASS' and report['head_sha']==head and report['tree']==m['source_tree'] and (report['legacy_stages'],report['added_stages'])==(50,5)
 assert browser['status']=='PASS' and browser['head_sha']==head and len(browser['views'])==10 and len(browser['mutations'])==12 and browser['barrier'] and browser['late_response_discarded'] and not browser['page_errors']
 assert all(x['hashes_rebound'] and x['cleared'] and x['direct_save_calls']==0 for x in browser['mutations'])
 data=json.loads((ROOT/'datasets/r3-002/manifest.json').read_text());tables={e['id']:{r['record_id']:r for r in [json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-002'/e['path']).read_bytes()).splitlines()]} for e in data['datasets']};presets=json.loads((ROOT/'research/r3-002/presets.json').read_text());count=0
 with zipfile.ZipFile(E/'browser-exports.zip') as z:
  assert z.testzip() is None and len(z.namelist())==30
  for p in presets:
   actual=[json.loads(l) for l in z.read(p['id']+'.jsonl').splitlines()];expected={rid:tables[p['view']['dataset']][rid] for rid in p['expected_ids']};assert len(actual)==p['expected_rows'] and {r['record_id']:r for r in actual}==expected
   cr=list(csv.DictReader(io.StringIO(z.read(p['id']+'.csv').decode())));assert len(cr)==len(actual)
   for r,c in zip(actual,cr):
    for k,v in r.items():
     s=c[k];x=json.loads(s) if isinstance(v,(list,dict,bool)) else int(s) if type(v) is int else float(s) if type(v) is float else None if v is None and s=='' else s
     assert x==v
   observation=json.loads(z.read(p['id']+'-observation.json'));assert set(observation['record_ids'])==set(expected) and observation['experiment_validation']['status']=='PASS' and observation['view']['provenance']['input_hash']==data['input_hash'];count+=len(actual)
 assert count==620
 return {'status':'PASS','source_head':head,'source_bindings':len(SOURCES),'data_artifacts':12,'saved_artifacts':4,'exact_browser_exports':count,'assessment':'implementation-owner saved evidence, not independent audit'}
if __name__=='__main__':print(json.dumps(check()))
