"""Exact primary-source witnesses and their propagation into boundary cells."""
import argparse,gzip,hashlib,json,subprocess
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
URL='https://arxiv.org/html/2007.01209v4'

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def generate():
    parent=ROOT/'datasets/phase-4/boundary-refinement.json';initial=json.loads(parent.read_text());w=[['569936821221962380720'],['569936821113563493509','472715493453327032']];cells=initial['cells']
    for r in cells:
        n,p,q,c=r['n'],r['p'],r['q'],int(r['c'])
        if (n,p,q,c)==(3,1,2,3):r.update(updated_global_existence='yes',reason='R008 introduction exact witness',witness=w,proof_ids=['C118'],reference_ids=['R008'])
        elif (n,p,q,c)==(3,2,1,-3):r.update(updated_global_existence='yes',reason='R008 witness and side exchange',witness=list(reversed(w)),proof_ids=['C118','T204'],reference_ids=['R008'])
        elif (n,p,q,c)==(3,1,3,-5):r.update(updated_global_existence='yes',reason='R008 witness with one negative cube2',witness=[w[0],w[1]+['2']],proof_ids=['C118','T208','C119'],reference_ids=['R008'])
        elif (n,p,q,c)==(3,3,1,5):r.update(updated_global_existence='yes',reason='R008 witness, negative cube2, side exchange',witness=[w[1]+['2'],w[0]],proof_ids=['C118','T208','T204','C119'],reference_ids=['R008'])
    source_hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['verification/literature_boundary4.py']}
    return {'schema_version':'4-literature-refinement','experiment_id':'boundary-literature-propagation','implementation_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'source_hashes':source_hashes,'parent_sha256':hashlib.sha256(parent.read_bytes()).hexdigest(),
        'input_hash':hashlib.sha256(canonical({'parent_sha256':hashlib.sha256(parent.read_bytes()).hexdigest(),'witness':w,'sources':source_hashes})).hexdigest(),'reference_id':'R008','source_url':URL,'source_location':'Introduction, displayed identity for k3; version4 2026-12-01','original_checked':'primary text read and exact integer identity checked 2026-12-10 JST','literature_witness':w,'cells':cells,'updated_statuses':dict(Counter(r['updated_global_existence'] for r in cells)),'whole_boundary_counts':{'yes':242+sum(r['updated_global_existence']=='yes' for r in cells),'no':298+sum(r['updated_global_existence']=='no' for r in cells),'unknown':sum(r['updated_global_existence']=='unknown' for r in cells)},'new_search':'none; primary witness propagation only','novelty':'known source and elementary propagation, no discovery claim'}


def check(data):
    parent=ROOT/'datasets/phase-4/boundary-refinement.json'
    if hashlib.sha256(parent.read_bytes()).hexdigest()!=data['parent_sha256']:raise ValueError('Literature parent hash')
    for p,h in data['source_hashes'].items():
        b=(ROOT/p).read_bytes()
        if hashlib.sha256(b).hexdigest()!=h or b!=subprocess.check_output(['git','show',data['implementation_sha']+':'+p],cwd=ROOT):raise ValueError('Literature producer revision')
    w=data['literature_witness'];x,y=[[int(a) for a in side] for side in w]
    if sum(a*a*a for a in x)-sum(a*a*a for a in y)!=3:raise ValueError('Primary identity')
    expected=hashlib.sha256(canonical({'parent_sha256':data['parent_sha256'],'witness':w,'sources':data['source_hashes']})).hexdigest()
    if expected!=data['input_hash']:raise ValueError('Literature input hash')
    before={r['record_id']:r for r in json.loads(parent.read_text())['cells']}
    if len(data['cells'])!=len(before) or {r['record_id'] for r in data['cells']}!=set(before):raise ValueError('Assessment coverage/duplicates')
    for r in data['cells']:
        b=before[r['record_id']]
        if (r['n'],r['p'],r['q'],r['c'])!=(b['n'],b['p'],b['q'],b['c']):raise ValueError('Changed Subject')
        if r['updated_global_existence']=='yes':
            x,y=[[int(a) for a in side] for side in r['witness']]
            if len(x)!=r['p'] or len(y)!=r['q'] or sum(a*a*a for a in x)-sum(a*a*a for a in y)!=int(r['c']):raise ValueError('Propagated witness')
        elif r['updated_global_existence']=='no':
            n,p,q,c=r['n'],r['p'],r['q'],int(r['c'])
            if not (p==0 and c>0 or q==0 and c<0 or n==3 and p==q==1 and abs(c)==2):raise ValueError('Unjustified nonexistence')
    if data['updated_statuses']!=dict(Counter(r['updated_global_existence'] for r in data['cells'])):raise ValueError('Status aggregation')
    expected_counts={'yes':242+data['updated_statuses'].get('yes',0),'no':298+data['updated_statuses'].get('no',0),'unknown':data['updated_statuses'].get('unknown',0)}
    if data['whole_boundary_counts']!=expected_counts:raise ValueError('Whole map aggregation')
    return {'status':'PASS','initial_unknown':32,'final_statuses':data['updated_statuses'],'whole_map':data['whole_boundary_counts'],'scope':'known primary witness propagation; no new large search'}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--generate',action='store_true');a=ap.parse_args();p=ROOT/'datasets/phase-4/boundary-final-assessment.json';data=generate() if a.generate else json.loads(p.read_text());r=check(data)
    if a.generate:p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(r))
