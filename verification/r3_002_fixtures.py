"""Hash-rebound negative fixtures. Not an arithmetic oracle."""
import copy,csv,gzip,hashlib,io,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
KINDS=['same-count-set','nonminimal-threshold','wrong-frontier','image-subject','wrong-image','wrong-fiber','missing-dataset','missing-condition','duplicate-condition','boolean-degree','false-complete','extra-profile-field']
def make(kind):
    if kind not in KINDS:raise ValueError(kind)
    manifest=json.loads((ROOT/'datasets/r3-002/manifest.json').read_text());payload={}
    def change(entry,fn):
        rows=[json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-002'/entry['path']).read_bytes()).splitlines()];fn(rows);entry['fields']=list(dict.fromkeys(k for r in rows for k in r))
        raw=b''.join(json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()+b'\n' for r in rows);packed=gzip.compress(raw,mtime=0);entry.update(bytes=len(raw),compressed_bytes=len(packed),sha256=hashlib.sha256(raw).hexdigest(),rows=len(rows));payload[entry['path']]=packed
        buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=entry['fields'],lineterminator='\n');w.writeheader()
        for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(list,dict,bool)) or v is None else str(v) for k,v in r.items()})
        b=buf.getvalue().encode();entry['csv_sha256']=hashlib.sha256(b).hexdigest();payload[entry['csv']]=gzip.compress(b,mtime=0)
    first=manifest['datasets'][0];sat=manifest['datasets'][1];pool=manifest['auxiliary_pools'][0]
    if kind=='same-count-set':change(first,lambda rs:rs[0].update(residues=[1],symmetric_difference=[1]))
    elif kind=='nonminimal-threshold':
        change(sat,lambda rs:rs[0].update(tau_plus=2,tau_exists=2,tau_all=2))
        change(pool,lambda rs:rs[0].update(tau_plus=2,tau_exists=2,tau_all=2,frontier=[[0,2],[1,1],[2,0]]))
    elif kind=='wrong-frontier':change(pool,lambda rs:next(r for r in rs if r['record_id']=='R32I-8-4')['frontier'][1].__setitem__(1,0))
    elif kind=='image-subject':change(first,lambda rs:rs[0].update(image_id='R32I-2-2'))
    elif kind=='wrong-image':
        def wrong(rs):
            r=next(r for r in rs if r['record_id']=='R32I-8-4');r['residues']=[0,3];r['fibers']=[[0,'4'],[3,'4']]
        change(pool,wrong)
    elif kind=='wrong-fiber':
        def wrong(rs):
            r=next(r for r in rs if r['record_id']=='R32I-8-4');r['fibers'][0][1]='3';r['fibers'][1][1]='5'
        change(pool,wrong)
    elif kind=='missing-dataset':manifest['datasets'].pop()
    elif kind=='missing-condition':change(first,lambda rs:rs.pop())
    elif kind=='duplicate-condition':change(first,lambda rs:rs.__setitem__(1,copy.deepcopy(rs[0])))
    elif kind=='boolean-degree':change(first,lambda rs:rs[0].update(m=True))
    elif kind=='false-complete':change(first,lambda rs:rs[0].update(complete=False))
    elif kind=='extra-profile-field':change(pool,lambda rs:[r.update(unchecked=True) for r in rs])
    if pool['path'] in payload:
        for e in manifest['datasets']:e['image_pool']=copy.deepcopy(pool)
    manifest['total_rows']=sum(e['rows'] for e in manifest['datasets']);payload['manifest.json']=json.dumps(manifest).encode()
    return payload

def materialize(target,kind):
    import shutil
    shutil.copytree(ROOT/'datasets/r3-002',target)
    for name,b in make(kind).items():(target/name).write_bytes(b)
