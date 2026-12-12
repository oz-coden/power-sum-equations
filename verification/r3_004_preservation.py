"""Protect all770 accepted R3-003 files; all R3-004 changes are additive."""
import json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE='e20707b9d04a897006a57633c0c9a6426b507308';TREE='565b4f4ad8031c45a55e1ce8fa6718b73e38cb6b'
def check():
 def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
 assert git('rev-parse',BASE+'^{tree}').decode().strip()==TREE;count=0
 for rec in git('ls-tree','-rz',BASE).split(b'\0'):
  if not rec:continue
  meta,p=rec.split(b'\t');p=p.decode();assert (ROOT/p).is_file() and git('hash-object','--',p).decode().strip()==meta.split()[2].decode(),p;count+=1
 assert count==770
 assert git('show','672a44fa3e1b2406d13fe167c42e4e15fdfee8f0:research/r3-004/plan.json')==(ROOT/'research/r3-004/plan.json').read_bytes()
 for p in ['research/r3-004/discovery-observations.json','research/r3-004/discovery-freeze.md']:assert git('show','5ed0ef3f1d026ad25d7b790e190cbb4d77d366e5:'+p)==(ROOT/p).read_bytes()
 ds=rows=0
 for phase in ['phase-3','phase-4','r3-001','r3-002','r3-003']:
  m=json.loads((ROOT/f'datasets/{phase}/manifest.json').read_text());ds+=len(m['datasets']);rows+=sum(d['rows'] for d in m['datasets'])
 assert(ds,rows)==(60,247055)
 return {'status':'PASS','accepted_sha':BASE,'accepted_tree':TREE,'byte_unchanged_files':count,'old_datasets':ds,'old_primary_rows':rows,'old_workflows_and_archives_unchanged':True}
if __name__=='__main__':print(json.dumps(check()))
