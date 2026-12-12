"""Preserve every accepted R3-001 blob and retain the complete CI step sequence."""
import json,subprocess
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1];BASE='5d93bd9f4fa3a280e08a44dbd3dbac0eb9778c1c';TREE='991210e8eb87e7548c068f10ac7ac5f3e2375dd1'
def check():
 def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
 assert git('rev-parse',BASE+'^{tree}').decode().strip()==TREE
 old={r.split(b'\t')[1].decode():r.split(b'\t')[0].split()[2].decode() for r in git('ls-tree','-rz',BASE).split(b'\0') if r};changed=[]
 for p,h in old.items():
  assert (ROOT/p).is_file(),'missing old path '+p
  if git('hash-object','--',p).decode().strip()!=h:
   assert p=='.github/workflows/verify.yml','changed old asset '+p;changed.append(p)
 oldwf=yaml.safe_load(git('show',BASE+':.github/workflows/verify.yml'));newwf=yaml.safe_load((ROOT/'.github/workflows/verify.yml').read_text());previous=oldwf['jobs']['verification'].pop('steps');current=newwf['jobs']['verification'].pop('steps');added=[s for s in current if 'R3-002' in s.get('name','')];retained=[s for s in current if s not in added]
 assert oldwf==newwf and retained==previous,'CI regression removed or rewritten'
 assert len(added)==3 and {s['name'] for s in added}=={'Verify R3-002 fixed mathematics and preserved assets','Validate R3-002 exact views and semantic failure','Upload R3-002 verification evidence'}
 for p in ['research/r3-002/plan.json','research/r3-002/hypothesis-freeze.json']:assert git('show','88676298d0d8e5554ac984783cbe52de0eaeabf2:'+p)==(ROOT/p).read_bytes(),'pre-observation freeze changed'
 sizes={};records={};datasets=0
 for phase in ['phase-3','phase-4','r3-001']:
  m=json.loads((ROOT/'datasets'/phase/'manifest.json').read_text());datasets+=len(m['datasets']);records[phase]=sum(e['rows'] for e in m['datasets'])
 assert datasets==54 and sum(records.values())==208290
 return {'status':'PASS','accepted_sha':BASE,'accepted_tree':TREE,'all_old_paths':len(old),'byte_unchanged':len(old)-len(changed),'scoped_changes':changed,'old_primary_datasets':datasets,'old_primary_rows':sum(records.values()),'all_old_proofs_notes_data_certificates_archives_receipts_unchanged':True,'retained_CI_steps':len(previous),'added_CI_steps':len(added)}
if __name__=='__main__':print(json.dumps(check()))
