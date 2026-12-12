"""No accepted file is edited; R3-003 lives in additive paths/workflow only."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE='1a491b6670e018bc2d704bd2d9c70ee73b5738af';TREE='706b54300e2ff0400f46a59f95393020702f990b'
def check():
 def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
 assert git('rev-parse',BASE+'^{tree}').decode().strip()==TREE
 records=git('ls-tree','-rz',BASE).split(b'\0');count=0
 for rec in records:
  if not rec:continue
  meta,p=rec.split(b'\t');p=p.decode();expected=meta.split()[2].decode();assert (ROOT/p).is_file(),p
  assert git('hash-object','--',p).decode().strip()==expected,'changed accepted asset '+p;count+=1
 for p in ['research/r3-003/plan.json','research/r3-003/evaluation-overlay.json','research/r3-003/acceptance-r3-002.md']:
  assert (ROOT/p).read_bytes()==git('show','cc4866cd6f935049632d3731a8c87260b9d8ed0f:'+p)
 for p in ['research/r3-003/discovery-observations.json','research/r3-003/discovery-freeze.md']:
  assert (ROOT/p).read_bytes()==git('show','b7e0a301ff65d6825db54fd2485183607cbdbd7f:'+p)
 ds=0;rows=0
 for phase in ['phase-3','phase-4','r3-001','r3-002']:
  m=json.loads((ROOT/f'datasets/{phase}/manifest.json').read_text());ds+=len(m['datasets']);rows+=sum(d['rows'] for d in m['datasets'])
 assert (ds,rows)==(58,243378)
 return {'status':'PASS','accepted_sha':BASE,'accepted_tree':TREE,'accepted_files_byte_unchanged':count,'old_primary_datasets':ds,'old_primary_rows':rows,'modified_old_paths':[],'old_workflow_unchanged':True}
if __name__=='__main__':print(json.dumps(check()))
