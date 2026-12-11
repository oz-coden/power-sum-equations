"""Bind the three scoped fixes while preserving mathematical and historical assets."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE='10bbcd933c3727a399db7c33afb7e8b8b237914e'
ALLOWED={'.github/workflows/verify.yml','analysis/r3-001-bootstrap.js','analysis/r3-001-contracts.js','research/r3-001/result-registry.json','research/r3-001/data-guide.md','verification/check_r3_001_evidence.py','verification/browser_r3_001.py','verification/run_r3_001.py'}
def check():
 git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 old={r.split(b'\t')[1].decode():r.split(b'\t')[0].split()[2].decode() for r in git('ls-tree','-rz',BASE).split(b'\0') if r};changes=[]
 for p,h in old.items():
  assert (ROOT/p).is_file(),p
  if git('hash-object','--',p).decode().strip()!=h:assert p in ALLOWED,p;changes.append(p)
 for p in old:
  if p.startswith(('datasets/','powersum/','formal/','verification/evidence/')):assert p not in changes,p
 for p in ['research/r3-001/mathematics.md','research/r3-001/mathematics-addendum.md','research/r3-001/hypothesis-freeze.json','research/r3-001/findings.json','analysis/app.js','verification/import_r3_001_history.py']:assert p not in changes
 current=json.loads((ROOT/'research/r3-001/result-registry.json').read_text());previous=json.loads(git('show',BASE+':research/r3-001/result-registry.json'))
 for a,b in zip(previous['nodes'],current['nodes']):assert a=={k:v for k,v in b.items() if k!='independent_ordinary_proof_review'}
 assert current['imported_ids']==previous['imported_ids'] and current['rejected_hypotheses']==previous['rejected_hypotheses']
 from verification.check_r3_001_evidence import check as evidence
 saved=evidence();assert saved['source_bindings']==24 and saved['artifacts']==8
 return {'status':'PASS','audited_base':BASE,'original_paths':len(old),'byte_unchanged':len(old)-len(changes),'scoped_changes':changes,'mathematical_data_and_proofs_unchanged':True,'old_source_bindings':24,'old_artifacts':8,'source_archive_sha256':hashlib.sha256((ROOT/'verification/evidence/r3-001/source-objects.json.gz').read_bytes()).hexdigest()}
if __name__=='__main__':print(json.dumps(check()))
