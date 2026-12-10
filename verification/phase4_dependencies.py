"""Declared Phase 0–4 proof DAG checks and reverse dependency query."""
import argparse,csv,hashlib,json,re,subprocess
from pathlib import Path
from .dependencies import closure,extract_ids
ROOT=Path(__file__).resolve().parents[1]
ACCEPTED='bc356e18829324c8bf0efcb15b51ff0feebfaafc'

def graph():return sum((json.loads((ROOT/'research/references'/p).read_text())['nodes'] for p in ['propositions.json','phase3-propositions.json','phase4-propositions.json']),[])

def query(ids):return {'changed':ids,'affected':sorted(closure(graph(),ids)),'automatic_disabling':False,'scope':'declared proof dependencies; prose may have undisclosed dependencies'}

def check():
    nodes=graph();closure(nodes,[]);ids={r['id'] for r in nodes};extension=json.loads((ROOT/'research/references/phase4-propositions.json').read_text())['nodes']
    refs=list(csv.DictReader((ROOT/'research/references/references.csv').open()));claims=list(csv.DictReader((ROOT/'research/references/claims.csv').open()));refids={r['reference_id'] for r in refs};claimids={r['claim_id'] for r in claims}
    if len(refs)!=len(refids) or len(claims)!=len(claimids):raise ValueError('Duplicate bibliography or claim')
    for n in extension:
        if any(r not in refids for r in n['source']):raise ValueError('Unknown source')
        if n['id'].startswith('C') and n['id'] not in claimids:raise ValueError('Missing claim')
    proof=(ROOT/'research/theory/phase4-propositions.md').read_text();known=ids|refids
    if extract_ids(proof)-known:raise ValueError('Unknown prose ID '+str(extract_ids(proof)-known))
    for tid in [f'T{i}' for i in range(401,412)]:
        if f'## {tid}：' not in proof:raise ValueError('Missing ordinary proof')
    # Preserve every audited research, arithmetic, search and legacy data file.
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only',ACCEPTED,'powersum','formal','datasets','research/theory','research/conjectures','research/phase-0','research/phase-1','research/phase-2','research/phase-3','analysis/contracts.js'],cwd=ROOT,text=True).splitlines()
    for p in paths:
        old=subprocess.check_output(['git','show',ACCEPTED+':'+p],cwd=ROOT)
        if (ROOT/p).read_bytes()!=old:raise ValueError('Audited asset changed: '+p)
    for p in ['references.csv','claims.csv','field-integration.csv']:
        rel='research/references/'+p;old=list(csv.DictReader(subprocess.check_output(['git','show',ACCEPTED+':'+rel],cwd=ROOT,text=True).splitlines()));new=list(csv.DictReader((ROOT/rel).open()))
        if new[:len(old)]!=old:raise ValueError('Historical ledger changed')
    return {'status':'PASS','nodes':len(nodes),'new_nodes':len(extension),'propositions':sum(n['id'].startswith('T') for n in nodes),'references':len(refs),'claims':len(claims),'audited_files_unchanged':len(paths),'dag':'acyclic; declared edges only'}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('changed',nargs='*');a=ap.parse_args();print(json.dumps(query(a.changed) if a.changed else check(),ensure_ascii=False))
