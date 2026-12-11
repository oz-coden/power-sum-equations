"""Verify the saved historical Phase 5 run, without calling it a current-head run."""
import gzip,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def check(root=ROOT):
    base=root/'verification/evidence/phase5';m=json.loads((base/'execution-manifest.json').read_text())
    spec={k:m[k] for k in ['verification_source_sha','source_tree','source_hashes','phase4_audited_sha','phase4_audited_tree']}
    if hashlib.sha256(json.dumps(spec,sort_keys=True,separators=(',',':')).encode()).hexdigest()!=m['input_hash']:raise ValueError('evidence input hash')
    tree=subprocess.check_output(['git','rev-parse',m['verification_source_sha']+'^{tree}'],cwd=root,text=True).strip()
    if tree!=m['source_tree']:raise ValueError('source tree')
    for path,expected in m['source_hashes'].items():
        body=subprocess.check_output(['git','show',m['verification_source_sha']+':'+path],cwd=root)
        if hashlib.sha256(body).hexdigest()!=expected:raise ValueError('historical source hash '+path)
    for name,entry in m['artifacts'].items():
        if Path(name).name!=name:raise ValueError('evidence path')
        body=(base/name).read_bytes()
        if len(body)!=entry['bytes'] or hashlib.sha256(body).hexdigest()!=entry['sha256']:raise ValueError('evidence hash '+name)
        if name.endswith('.json.gz'):
            raw=gzip.decompress(body)
            if hashlib.sha256(raw).hexdigest()!=entry['uncompressed_sha256']:raise ValueError('expanded evidence hash')
            report=json.loads(raw)
            if report['status']!='PASS':raise ValueError('saved verdict')
            if name=='self-verification.json.gz' and report['head_sha']!=m['verification_source_sha']:raise ValueError('saved source head')
    return {'status':'PASS','artifacts':len(m['artifacts']),'source_bindings':len(m['source_hashes']),'historical_source_sha':m['verification_source_sha'],'scope':'saved historical run, not a substitute for final-head CI'}
if __name__=='__main__':print(json.dumps(check()))
