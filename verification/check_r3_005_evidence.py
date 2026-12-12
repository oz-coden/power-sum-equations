"""Source-bound evidence plus semantic export verification; not a new general proof."""
import gzip,hashlib,json,pathlib,subprocess,zipfile
from verification.r3_005_view import validate_pair
from verification.r3_005_m01_fixtures import mutations
ROOT=pathlib.Path(__file__).resolve().parents[1];E=ROOT/'verification/evidence/r3-005-m01'
SOURCES=['experiments/r3_005.py','experiments/analyze_r3_005.py','verification/r3_005_checker.py','verification/r3_005_exports.py','verification/r3_005_preservation.py','verification/r3_005_research.py','verification/test_r3_005.py','verification/run_r3_005.py','verification/browser_r3_005.py','verification/check_r3_005_evidence.py','research/r3-005/plan.json','research/r3-005/mathematics.md','research/r3-005/result-registry.json','research/r3-005/hypotheses.json','research/r3-005/prime-power-frontiers.json','research/r3-005/scope-counterexample.json','research/r3-005/symbolic-study.json','research/r3-005/monotonic.smt2','research/r3-005/concave.smt2','research/r3-005/discovery-freeze.md','research/r3-005/discovery-observations.json','research/r3-005/confirmation-observations.json','research/r3-005/comparison-observations.json','research/r3-005/gallery-observations.json','research/r3-005/reproduce.py','research/r3-005/evaluation-overlay.json','research/r3-005/correction-L01.md','analysis/r3-004.html','analysis/r3-004-math.js','analysis/r3-004-app.js']
SOURCES += ['verification/r3_005_view.py','verification/r3_005_m01_fixtures.py','verification/test_r3_005_m01.py','verification/r3_005_m01_preservation.py','verification/r3_005_m01_rebinding.py','verification/build_r3_005_m01_evidence.py','.github/workflows/r3-005.yml']
def check():
 sha=lambda b:hashlib.sha256(b).hexdigest();m=json.loads((E/'manifest.json').read_text());head=m['source_sha'];assert subprocess.check_output(['git','rev-parse',head+'^{tree}'],cwd=ROOT,text=True).strip()==m['source_tree'] and set(m['source_hashes'])==set(SOURCES)
 for p,h in m['source_hashes'].items():assert sha((ROOT/p).read_bytes())==h==sha(subprocess.check_output(['git','show',head+':'+p],cwd=ROOT))
 assert set(m['data_hashes'])=={str(p.relative_to(ROOT)) for p in (ROOT/'datasets/r3-005').iterdir() if p.is_file()}
 for p,h in m['data_hashes'].items():assert sha((ROOT/p).read_bytes())==h
 assert set(m['artifacts'])=={'self-verification.json.gz','browser.json.gz','browser-exports.zip','P37.png','P127.png'}
 for p,d in m['artifacts'].items():
  b=(E/p).read_bytes();assert sha(b)==d['sha256'] and len(b)==d['bytes']
 r=json.loads(gzip.decompress((E/'self-verification.json.gz').read_bytes()));b=json.loads(gzip.decompress((E/'browser.json.gz').read_bytes()));assert r['status']==b['status']=='PASS' and r['head_sha']==b['head_sha']==head and r['tree']==m['source_tree'] and r['legacy_stages']==68 and r['added_stages']==len(r['checks'])==6
 for c in r['checks']:
  if 'status'in c['result']:assert c['result']['status']=='PASS'
 assert r['checks'][0]['result']['primary_rows']==9846 and r['checks'][0]['result']['failures']==[] and r['checks'][1]['result']['ordinary_proofs']==6 and r['checks'][1]['result']['SMT_proofs']==0 and r['checks'][3]['result']['unchanged_files']==822 and r['checks'][4]['result']['exact_export_points']==1534
 assert 'Ran 17 tests' in r['checks'][2]['result']['unittest_output']
 gallery=json.loads((ROOT/'research/r3-005/gallery-observations.json').read_text());expected_cases={(v['P'],kind):ui_valid for i,v in enumerate(gallery) for kind,bad,ui_valid in mutations(v,gallery[1-i])};actual_cases=b.get('m01_contract',[]);assert len(actual_cases)==len(expected_cases)==56
 assert {(c['P'],c['kind']) for c in actual_cases}==set(expected_cases)
 for case in actual_cases:assert case['UI_accepts'] is case['Python_view_accepts'] is expected_cases[case['P'],case['kind']] and case['recovered'] is True and case['saved_slot_accepts'] is False
 assert b['real_http'] and len(b['views'])==2 and not b['page_errors'];rows={r['record_id']:r for r in [json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-005/collisions.jsonl.gz').read_bytes()).splitlines()]};total=0
 with zipfile.ZipFile(E/'browser-exports.zip') as z:
  assert set(z.namelist())=={'37-3-3.csv','37-3-3.json','127-6-6.csv','127-6-6.json'} and z.testzip() is None
  for v,(P,p,q) in zip(b['views'],[(37,3,3),(127,6,6)]):
   name=f'{P}-{p}-{q}';view=json.loads(z.read(name+'.json'));n=validate_pair(z.read(name+'.csv'),view,(P,p,q));expected=rows[f'R35S-{P}-{(P-1)//3}-{p}-{q}'];assert v['record_id']==expected['record_id'] and v['family_id']==expected['family_id'] and v['points']==n==expected['points'] and v['histogram']==expected['histogram'] and v['CSV_semantic'] and v['restore'];assert v['new_data_source']=='01f2fd0499f8019965b5ae1948378abe61e5d1eb';total+=n
 assert total==434
 return {'status':'PASS','source_sha':head,'source_bindings':len(SOURCES),'semantic_export_points':total,'assessment':'owner self-verification, not independent audit','scope':'source/hash/report and bounded export semantics; global ordinary proofs separate'}
if __name__=='__main__':print(json.dumps(check()))
