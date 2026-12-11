"""Retain all accepted Phase 5 paths; permit only scoped R4 navigation/plan edits."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE='fa4e51b79da447eb97d8fad71ff698766feed0bb';MERGE='42aab7e7cfe986f59dc1e32bd7549e53e83c1fda';TREE='e29d48a7c10ac21a00a21346bf30f14af14a5fe9'
ALLOWED={'README.md','research/README.md','.github/workflows/verify.yml','analysis/tours.html','research/phase-5/researcher-guide.md','research/phase-5/limitations.md','research/phase-5/research-tracks.json','research/phase-5/research-tracks.md','research/phase-5/rq-crosswalk.md'}
REPLACEMENTS={
 'research/phase-5/researcher-guide.md':('今回の推奨断面は描画省略0を実ブラウザで検査した。','10条件とも点数上限による省略は0。prime-gcdには次数0でprime_gcd未定義の18行があり、描画対象外となるが、表・exportには保持される。'),
 'research/phase-5/limitations.md':('今回の10推奨断面は実ブラウザで省略0を確認するが、任意変更後の表示全体は別に確認する。','10条件とも点数上限による省略は0。prime-gcdは1818抽出行のうち次数0でprime_gcd未定義の18行が描画対象外となり、1800点を描く。欠損18行も表・exportに保持される。任意変更後の表示全体は別に確認する。'),
 'analysis/tours.html':('<a href="boundary.html">572セルの判定履歴</a>','<a href="r4-001.html">現在の572セル</a> · <a href="boundary.html">Phase 4/5の判定履歴</a>')}
def need(v,m):
 if not v:raise ValueError(m)
def check(root=ROOT):
 old=lambda p:subprocess.check_output(['git','show',BASE+':'+p],cwd=root)
 for rev in [BASE,MERGE]:need(subprocess.check_output(['git','rev-parse',rev+'^{tree}'],cwd=root,text=True).strip()==TREE,'accepted tree')
 tree=subprocess.check_output(['git','ls-tree','-rz',BASE],cwd=root).split(b'\0');unchanged=[];changed=[];protected=[]
 for raw in filter(None,tree):
  meta,p=raw.split(b'\t');p=p.decode();need((root/p).is_file(),'missing old path '+p);blob=meta.decode().split()[2];current=subprocess.check_output(['git','hash-object','--',p],cwd=root,text=True).strip()
  if current==blob:unchanged.append(p)
  else:need(p in ALLOWED,'changed audited asset '+p);changed.append(p)
  if p.startswith(('datasets/','powersum/','formal/','verification/evidence/','research/theory/','research/notes/')):need(current==blob,'protected mathematics/data/evidence '+p);protected.append(p)
 for p,(a,b) in REPLACEMENTS.items():need((root/p).read_text()==old(p).decode().replace(a,b),'edit exceeded L01/navigation scope '+p)
 p='research/phase-5/research-tracks.json';before=json.loads(old(p));after=json.loads((root/p).read_text());need({k:v for k,v in before.items() if k!='tracks'}=={k:v for k,v in after.items() if k!='tracks'},'track envelope')
 need([t for t in before['tracks'] if t['id']!='R4']==[t for t in after['tracks'] if t['id']!='R4'],'R1-R3/R5/R6 changed')
 history=json.loads((root/'research/r4-001/track-history.json').read_text());need(history['before']==next(t for t in before['tracks'] if t['id']=='R4') and history['after']==next(t for t in after['tracks'] if t['id']=='R4'),'R4 history')
 p='research/phase-5/research-tracks.md';a=old(p).decode();b=(root/p).read_text();strip=lambda s:s.split('## R4 —')[0]+s.split('## R5 —')[1];need(strip(a)==strip(b),'other rendered tracks changed')
 p='research/phase-5/rq-crosswalk.md';strip=lambda s:'\n'.join(v for v in s.splitlines() if not v.startswith('| RQ08 '));need(strip(old(p).decode())==strip((root/p).read_text()),'other RQs changed')
 overlay=json.loads((root/'datasets/r4-001/boundary-overlay.json').read_text());need([u['record_id'] for u in overlay['updates']]==['P4-finite-boundaries-000229','P4-finite-boundaries-000276'],'unrelated sparse update')
 registry=json.loads((root/'research/r4-001/result-registry.json').read_text());nodes={n['id']:n for n in registry['nodes']};imports=set(registry['imported_ids']);need(len(nodes)==len(registry['nodes'])==5,'R4 proof IDs');done=set();active=set()
 def visit(n):
  if n in imports:return
  need(n in nodes and n not in active,'R4 dependency cycle/unknown')
  if n in done:return
  active.add(n)
  for dep in nodes[n]['dependencies']:visit(dep)
  active.remove(n);done.add(n)
 for n in nodes:visit(n)
 return {'status':'PASS','accepted_sha':MERGE,'audited_sha':BASE,'tree':TREE,'audited_paths':len(unchanged)+len(changed),'unchanged_files':len(unchanged),'scoped_changes':changed,'protected_math_data_evidence_files':len(protected),'all_old_paths_retained':True,'all_historical_guarantees_and_570_other_cells_unchanged':True}
if __name__=='__main__':print(json.dumps(check()))
