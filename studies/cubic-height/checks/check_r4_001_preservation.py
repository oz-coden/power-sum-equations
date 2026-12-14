"""Validate R4 input, track history and overlay contracts."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE='fa4e51b79da447eb97d8fad71ff698766feed0bb';MERGE='42aab7e7cfe986f59dc1e32bd7549e53e83c1fda';TREE='e29d48a7c10ac21a00a21346bf30f14af14a5fe9'
REPLACEMENTS={
 'research/phase-5/researcher-guide.md':('今回の推奨断面は描画省略0を実ブラウザで検査した。','10条件とも点数上限による省略は0。prime-gcdには次数0でprime_gcd未定義の18行があり、描画対象外となるが、表・exportには保持される。'),
 'research/phase-5/limitations.md':('今回の10推奨断面は実ブラウザで省略0を確認するが、任意変更後の表示全体は別に確認する。','10条件とも点数上限による省略は0。prime-gcdは1818抽出行のうち次数0でprime_gcd未定義の18行が描画対象外となり、1800点を描く。欠損18行も表・exportに保持される。任意変更後の表示全体は別に確認する。'),
 'analysis/tours.html':('<a href="boundary.html">572セルの判定履歴</a>','<a href="r4-001.html">現在の572セル</a> · <a href="boundary.html">Phase 4/5の判定履歴</a>')}
def need(v,m):
 if not v:raise ValueError(m)
def check(root=ROOT):
 old=lambda p:subprocess.check_output(['git','show',BASE+':'+p],cwd=root)
 for rev in [BASE,MERGE]:need(subprocess.check_output(['git','rev-parse',rev+'^{tree}'],cwd=root,text=True).strip()==TREE,'accepted tree')
 for p in ['research/theory/phase4-recurrence-supplement.md','datasets/phase-4/manifest.json']:
  need((root/p).read_bytes()==old(p),'historical R4 input '+p)
 # Compare the original scope of the boundary update in its published Git snapshot.
 snapshot=lambda p:subprocess.check_output(['git','show','7e71cd513602f7ad62f08b4097acfd601d88c39f:'+p],cwd=root,text=True)
 for p,(a,b) in REPLACEMENTS.items():need((snapshot(p) if p.endswith('.md') else (root/p).read_text())==old(p).decode().replace(a,b),'edit exceeded L01/navigation scope '+p)
 p='research/phase-5/research-tracks.json';before=json.loads(old(p));after=json.loads(snapshot(p));need({k:v for k,v in before.items() if k!='tracks'}=={k:v for k,v in after.items() if k!='tracks'},'track envelope')
 need([t for t in before['tracks'] if t['id']!='R4']==[t for t in after['tracks'] if t['id']!='R4'],'R1-R3/R5/R6 changed')
 history=json.loads(snapshot('research/r4-001/track-history.json'));need(history['before']==next(t for t in before['tracks'] if t['id']=='R4') and history['after']==next(t for t in after['tracks'] if t['id']=='R4'),'R4 history')
 p='research/phase-5/research-tracks.md';a=old(p).decode();b=snapshot(p);strip=lambda s:s.split('## R4 —')[0]+s.split('## R5 —')[1];need(strip(a)==strip(b),'other rendered tracks changed')
 p='research/phase-5/rq-crosswalk.md';strip=lambda s:'\n'.join(v for v in s.splitlines() if not v.startswith('| RQ08 '));need(strip(old(p).decode())==strip(snapshot(p)),'other RQs changed')
 published={
   "research/phase-5/rq-crosswalk.md": "a0324725899d404428f19dabb5b9bc2f021ca2c50e47b69d1a16e9febff8bd2d",
   "research/phase-5/researcher-guide.md": "57ebb6967961fc83a3cc5cec438fd4874c4501bc0253a5a8f16d7addf11b7f56",
   "research/phase-5/limitations.md": "73b0e081f9f2de3b654fe7ae8da93d2ced77c4110848ced282d2c4caa9df979b"
 }
 for p,h in published.items():need(hashlib.sha256((root/p).read_bytes()).hexdigest()==h,'boundary documentation '+p)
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
 return {'status':'PASS','accepted_sha':MERGE,'audited_sha':BASE,'tree':TREE,'all_historical_guarantees_and_570_other_cells_unchanged':True}
if __name__=='__main__':print(json.dumps(check()))
