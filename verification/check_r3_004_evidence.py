"""Source/hash and named export consistency; separate from full arithmetic validation."""
import csv,gzip,hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'verification/evidence/r3-004'
SOURCES=['experiments/r3_004.py','experiments/analyze_r3_004.py','verification/r3_004_checker.py','verification/r3_004_research.py','verification/test_r3_004.py','verification/test_r3_004.cjs','verification/r3_004_preservation.py','verification/r3_004_evidence_consistency.py','verification/run_r3_004.py','verification/browser_r3_004.py','verification/check_r3_004_evidence.py','research/r3-004/plan.json','research/r3-004/mathematics.md','research/r3-004/result-registry.json','research/r3-004/hypotheses.json','research/r3-004/discovery-observations.json','research/r3-004/confirmation-observations.json','research/r3-004/comparison-observations.json','research/r3-004/gallery-presets.json','research/r3-004/reproduce.py','research/r3-004/evaluation-overlay.json','analysis/r3-004.html','analysis/r3-004-math.js','analysis/r3-004-app.js']
def check():
 def sha(b):return hashlib.sha256(b).hexdigest()
 def equal(a,b):assert json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)
 m=json.loads((E/'manifest.json').read_text());head=m['source_sha'];assert subprocess.check_output(['git','rev-parse',head+'^{tree}'],cwd=ROOT,text=True).strip()==m['source_tree'];assert set(m['source_hashes'])==set(SOURCES)
 for p,h in m['source_hashes'].items():assert sha((ROOT/p).read_bytes())==h==sha(subprocess.check_output(['git','show',head+':'+p],cwd=ROOT)),p
 assert set(m['data_hashes'])=={str(p.relative_to(ROOT)) for p in (ROOT/'datasets/r3-004').iterdir() if p.is_file()}
 for p,h in m['data_hashes'].items():assert sha((ROOT/p).read_bytes())==h,p
 assert set(m['artifacts'])=={'self-verification.json.gz','browser.json.gz','browser-exports.zip','P37.png','P127.png'}
 for p,d in m['artifacts'].items():
  v=(E/p).read_bytes();assert len(v)==d['bytes'] and sha(v)==d['sha256']
 r=json.loads(gzip.decompress((E/'self-verification.json.gz').read_bytes()));b=json.loads(gzip.decompress((E/'browser.json.gz').read_bytes()));assert r['status']=='PASS' and r['head_sha']==head and r['tree']==m['source_tree'] and len(r['checks'])==r['added_stages']==7 and r['legacy_stages']==61
 for c in r['checks']:
  if 'status'in c['result']:assert c['result']['status']=='PASS'
 assert r['checks'][0]['result']['primary_rows']==23825 and r['checks'][0]['result']['prime_families']==80 and r['checks'][0]['result']['comparison_families']==7
 assert r['checks'][1]['result']['exact_collision_window_cells']==23334 and r['checks'][3]['result']['groups']==24
 assert r['checks'][4]['result']['byte_unchanged_files']==770
 assert b['status']=='PASS' and b['head_sha']==head and b['real_http'] and not b['page_errors'] and len(b['cases'])==4 and len(b['rejections'])==5
 expected=[(37,2,2,43),(127,4,4,157),(37,0,0,1),(127,12,12,1333)];total=0
 with zipfile.ZipFile(E/'browser-exports.zip') as z:
  names={f'{P}-{p}-{q}.{ext}' for P,p,q,n in expected for ext in ['json','csv']}|{f'recovered-{kind}.json' for kind in ['wrong_subject','wrong_source','boolean','out_of_bounds','extra']};assert set(z.namelist())==names and z.testzip() is None
  for (P,p,q,n),case in zip(expected,b['cases']):
   equal(case,{'P':P,'p':p,'q':q,'exact_points':n,'CSV_exact':True,'view_restore':True});v=json.loads(z.read(f'{P}-{p}-{q}.json'));assert (v['P'],v['m'],v['p'],v['q'])==(P,(P-1)//3,p,q) and v['family_id']==f'R34F-{P}-{(P-1)//3}' and v['generation_sha']=='1f69708f6406769a4436f4a8737f5c9777807af7' and v['input_hash']=='fa6bc27d5137cc1bfc08648a64fc0c9c883a4128bc36e81fa42fc820873408c7'
   rs=list(csv.DictReader(io.StringIO(z.read(f'{P}-{p}-{q}.csv').decode())));assert len(rs)==n and len({(x['u'],x['v']) for x in rs})==n;total+=n
  valid=json.loads(z.read('37-2-2.json'))
  for c in b['rejections']:
   assert c['cleared'] and c['save_disabled'] and c['recovered'];equal(json.loads(z.read('recovered-'+c['kind']+'.json')),valid)
 assert total==1534
 return {'status':'PASS','source_sha':head,'source_bindings':len(SOURCES),'exported_integer_points':total,'artifacts':5,'scope':'source/hash/named summary/export consistency; full arithmetic and general ordinary proof are separate','assessment':'implementation-owner evidence, not independent audit'}
if __name__=='__main__':print(json.dumps(check()))
