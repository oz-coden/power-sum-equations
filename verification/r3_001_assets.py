"""Preserve accepted R4 assets while binding the additive R3 result and L01 fix."""
import csv,gzip,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE='a9af8652f05c83cfdb0f2adc6d067745c44ef304';TREE='02753e15abc07a4c25a76518a917acd50bda426a'
ALLOWED={'README.md','research/README.md','.github/workflows/verify.yml','analysis/r4-001-contracts.js','analysis/r4-001-app.js','verification/r4_001_checker.py','verification/test_r4_001.py','verification/test_r4_001.cjs','verification/browser_r4_001.py'}
def sha(b):return hashlib.sha256(b).hexdigest()
def check():
 def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
 def read(p):return json.loads((ROOT/p).read_bytes())
 assert git('rev-parse',BASE+'^{tree}').decode().strip()==TREE==git('rev-parse','bb637bac^{tree}').decode().strip();old={line.split(b'\t')[1].decode():line.split(b'\t')[0].split()[2].decode() for line in git('ls-tree','-rz',BASE).split(b'\0') if line};changed=[];unchanged=[]
 for p,blob in old.items():
  assert (ROOT/p).is_file(),'missing '+p
  if git('hash-object','--',p).decode().strip()!=blob:
   assert p in ALLOWED,'unapproved old asset '+p;changed.append(p)
  else:unchanged.append(p)
 assert all(p in unchanged for p in old if p.startswith(('datasets/','formal/','powersum/','verification/evidence/','research/theory/','research/notes/')))
 nodes=[n for f in ['propositions','phase3-propositions','phase4-propositions'] for n in read('research/references/'+f+'.json')['nodes']];assert len(nodes)==186 and sum(n['id'].startswith('T') for n in nodes)==56
 assert len(list(csv.DictReader((ROOT/'research/references/claims.csv').open())))==121 and len(list(csv.DictReader((ROOT/'research/references/references.csv').open())))==66
 local=read('research/r3-001/result-registry.json');ln={n['id']:n for n in local['nodes']};assert len(ln)==6 and not set(ln)&{n['id'] for n in nodes};assert all(d in local['imported_ids'] for n in ln.values() for d in n['dependencies'])
 m=read('datasets/r3-001/manifest.json');source=m['implementation_sha'];assert git('merge-base',BASE,source).decode().strip()==BASE
 assert not git('ls-tree','-r','--name-only',source,'datasets/r3-001'),'formal generation source must precede new data'
 assert git('show','899e237:experiments/r3_001-spec.json')==(ROOT/'experiments/r3_001-spec.json').read_bytes();assert git('show','318f922:research/r3-001/hypothesis-freeze.json')==(ROOT/'research/r3-001/hypothesis-freeze.json').read_bytes()
 execution=read('datasets/r3-001/execution.json');assert execution['status']=='PASS' and execution['joint_wall_seconds']<=60 and execution['total_rows']==48040
 assert max(x['result'].get('generation',{}).get('max_rss_kib',x['result'].get('maximum_rss_kib',0)) for x in execution['measurements'])<=512*1024
 bytes_now=sum(p.stat().st_size for p in (ROOT/'datasets/r3-001').iterdir() if p.is_file());assert bytes_now<=50000000
 m4=read('datasets/r4-001/manifest.json')
 from verification.r4_l01_sources import check_source
 for path,h in m4['binding']['source_hashes'].items():check_source(ROOT,m4,path,h)
 assert sha((ROOT/'analysis/app.js').read_bytes())=='49010672fe5bf05f6453f6ec0c9e48dc4b76a5a0040c9058b0b9fbb82aa8ae36'
 return {'status':'PASS','accepted_r4_sha':BASE,'accepted_r4_tree':TREE,'old_paths':len(old),'unchanged':len(unchanged),'scoped_changes':changed,'all_original_mathematical_data_unchanged':True,'old_propositions':56,'old_claims':121,'old_references':66,'old_declaration_nodes':186,'new_local_propositions':6,'saved_new_data_bytes':bytes_now,'formal_generation_source':source}
if __name__=='__main__':print(json.dumps(check()))
