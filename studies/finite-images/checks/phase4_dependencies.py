"""Check current proof dependencies and citations."""
import argparse,csv,json
from pathlib import Path
from .dependencies import closure,extract_ids
ROOT=Path(__file__).resolve().parents[1]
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
    return {'status':'PASS','nodes':len(nodes),'new_nodes':len(extension),'propositions':sum(n['id'].startswith('T') for n in nodes),'references':len(refs),'claims':len(claims),'dag':'acyclic; declared edges only'}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('changed',nargs='*');a=ap.parse_args();print(json.dumps(query(a.changed) if a.changed else check(),ensure_ascii=False))
