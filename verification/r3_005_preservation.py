"""Protect all822 accepted files and frozen research order, without rewriting history."""
import hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1];BASE='083e50b9e0e658050adb135a097ec929fa3cdcbd';TREE='e33b45e8fb9a558205e1b6925539055b1aea4f5b'
def check():
 def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
 assert git('rev-parse',BASE+'^{tree}').decode().strip()==TREE;n=0
 for rec in git('ls-tree','-rz',BASE).split(b'\0'):
  if not rec:continue
  m,p=rec.split(b'\t');p=p.decode();assert (ROOT/p).is_file() and git('hash-object','--',p).decode().strip()==m.split()[2].decode(),p;n+=1
 assert n==822
 for head,ps in [('b647b0964b012d2ee414df4fd8dddec835f895eb',['research/r3-005/plan.json']),('64aa58d166032df3e82d874ed40c35589de59cf8',['research/r3-005/discovery-freeze.md','research/r3-005/discovery-observations.json'])]:
  for p in ps:assert git('show',head+':'+p)==(ROOT/p).read_bytes()
 ds=rows=0
 for name in ['phase-3','phase-4','r3-001','r3-002','r3-003','r3-004']:
  m=json.loads((ROOT/f'datasets/{name}/manifest.json').read_text());ds+=len(m['datasets']);rows+=sum(d['rows'] for d in m['datasets'])
 assert (ds,rows)==(62,270880)
 return {'status':'PASS','accepted_sha':BASE,'accepted_tree':TREE,'unchanged_files':n,'old_main_datasets':ds,'old_primary_rows':rows}
if __name__=='__main__':print(json.dumps(check()))
