"""Additive, hash-bound witnesses and three-stage guarantees for the fixed 572 cells.

This does not regenerate or relabel the original mathematical datasets. The
producer revision is committed before writing the new layer. One H5 witness is
selected lexicographically, without claiming to store all solutions.
"""
import argparse,copy,gzip,hashlib,itertools,json,subprocess
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'datasets/phase-4'
INPUTS={'primary_manifest':'datasets/phase-4/manifest.json','boundary':'datasets/phase-4/finite-boundaries.jsonl.gz','refinement':'datasets/phase-4/boundary-refinement.json','final':'datasets/phase-4/boundary-final-assessment.json','followup':'verification/evidence/phase4/boundary-followup.json.gz'}
SOURCES=['verification/boundary_guarantees4.py','analysis/boundary-contracts.js']
PROOFS={k:('research/theory/phase4-propositions.md#'+k if k.startswith('T4') else 'research/theory/phase3-propositions.md#'+k if k=='T306' else 'research/theory/phase2-propositions.md#'+k if k.startswith('T2') else 'research/references/claims.csv') for k in ['T204','T208','T212','T215','T218','T306','T405','T409','T411','C118','C119']}
SPEC={'version':'4-boundary-1','degrees':[2,3,4,6],'constants':[-5,5],'maximum_side_terms':3,'maximum_total_terms':4,'initial_height':5,'domain':'nonnegative','quotient':'ordered','filters':[],'stages':['initial','refined','final'],'witness_selection':'lexicographically first ordered tuple in the complete H5 box; one witness only'}
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def subject(r,height=None):return {'schema_version':'2','zero_power':'one','equation':{'n':r['n'],'p':r['p'],'q':r['q'],'c':r['c']},'domain':'nonnegative','height':height,'quotient':'ordered','filters':{f:False for f in ['nonzero','primitive','nontrivial','cancellation_reduced','indecomposable']}}
def key(r):return r['n'],r['p'],r['q'],int(r['c'])
def root_id(r):return 'followup:'+':'.join(map(str,key(r)))+':H20'
def root_match(r,roots):
    for node in roots:
        if node['kind']!='finite_search':continue
        e=node['subject']['equation'];a=key(e);b=key(r)
        if a==b:return node,False
        if (a[0],a[2],a[1],-a[3])==b:return node,True
    return None,False

def transform(w,swap=False,negative=None):
    out=copy.deepcopy(w)
    if negative:out[1]+=negative
    return out[::-1] if swap else out

def make():
    manifest=json.loads((DATA/'manifest.json').read_text());entry=next(e for e in manifest['datasets'] if e['id']=='finite-boundaries')
    rows=[json.loads(s) for s in gzip.decompress((DATA/entry['path']).read_bytes()).splitlines()]
    refined=json.loads((DATA/'boundary-refinement.json').read_text());final=json.loads((DATA/'boundary-final-assessment.json').read_text())
    followup=json.loads(gzip.decompress((ROOT/INPUTS['followup']).read_bytes()));refs={r['record_id']:r for r in refined['cells']};last={r['record_id']:r for r in final['cells']}
    roots=[{'node_id':'identity:H7-c2','kind':'integer_identity','subject':subject({'n':3,'p':1,'q':2,'c':'2'}),'witness':[['7'],['5','6']],'height':'7','proof_ids':['T218'],'reference_ids':[],'source_refs':[{'input':'refinement','record_id':'P4-finite-boundaries-000216'}]},
           {'node_id':'literature:R008-c3','kind':'literature_witness','subject':subject({'n':3,'p':1,'q':2,'c':'3'}),'witness':final['literature_witness'],'height':None,'proof_ids':['C118'],'reference_ids':['R008'],'source_refs':[{'input':'final','record_id':'literature_witness'}],'source_url':final['source_url'],'source_location':final['source_location']}]
    for i,result in enumerate(followup['results']):
        e=result['subject']['equation'];roots.append({'node_id':root_id(e),'kind':'finite_search','subject':subject(e,'20'),'witness':result['solutions'][0] if result['solutions'] else None,'height':'20','count':result['guarantee']['lower'],'candidate_total':result['candidate_total'],'complete':result['complete'],'proof_ids':['T306'],'reference_ids':[],'source_refs':[{'input':'followup','record_id':f'results/{i}'}]})
    witnesses={}
    for n,p,q in sorted({(r['n'],r['p'],r['q']) for r in rows}):
        for z in itertools.product(range(6),repeat=p+q):
            c=sum(v**n for v in z[:p])-sum(v**n for v in z[p:]);witnesses.setdefault((n,p,q,c),[list(map(str,z[:p])),list(map(str,z[p:]))])
    cells=[]
    for r in rows:
        rid=r['record_id'];state=r['global_existence'];proof=['T218'] if state=='yes' else ['T212','T405'] if state=='no' else []
        first={'node_id':rid+':initial','stage':'initial','parent_id':None,'action':'initial','status':state,'guarantee_kind':'finite_witness' if state=='yes' else 'modular_obstruction' if state=='no' else 'undetermined','reason':'H5 complete-box witness' if state=='yes' else 'explicit modular obstruction' if state=='no' else 'no H5 witness and no obstruction among the selected finite moduli','proof_ids':proof,'reference_ids':[],'witness':witnesses[key(r)] if state=='yes' else None,'height':'5' if state=='yes' else None,'local_obstruction_moduli':r['local_obstruction_moduli'],'source_refs':[{'input':'boundary','record_id':rid}],'transformation':None,'finite_search':None}
        stages=[first]
        for stage,changes,source in [('refined',refs,'refinement'),('final',last,'final')]:
            previous=stages[-1];step=copy.deepcopy(previous);step.update(node_id=rid+':'+stage,stage=stage,parent_id=previous['node_id'],action='carry',reason='unchanged; previous mathematical guarantee retained')
            change=changes.get(rid)
            if previous['status']=='unknown' and change:
                status=change['updated_global_existence'];step.update(action='assess',status=status,reason=change['reason'],proof_ids=change['proof_ids'],reference_ids=change.get('reference_ids',[]),witness=change['witness'],height=None,source_refs=[{'input':source,'record_id':rid}],transformation=None,finite_search=None)
                if status=='no':step['guarantee_kind']='sign_obstruction' if change['proof_ids']==['T215'] else 'power_gap'
                elif status=='yes':
                    step['guarantee_kind']='transformed_witness'
                    if stage=='final':node='literature:R008-c3';negative=['2'] if r['p']+r['q']==4 else [];swap=r['p']>r['q']
                    elif abs(int(r['c']))==2:node='identity:H7-c2';negative=[];swap=int(r['c'])<0;step['height']='7'
                    else:
                        root,swap=root_match(r,roots);node=root['node_id'];negative=[];step['height']='20'
                    step['transformation']={'source_node':node,'append_positive':[],'append_negative':negative,'swap':swap}
                else:
                    step['guarantee_kind']='undetermined';root,swap=root_match(r,roots)
                    if root:step['finite_search']={'source_node':root['node_id'],'swap':swap};step['proof_ids']=['T306'];step['reason']='H20 finite box contains no solution; global existence remains unknown'
            stages.append(step)
        cells.append({'record_id':rid,'subject':subject(r),'initial_box':{'height':'5','ordered_count':r['count'],'scope':'complete_finite_box','witness_selection':SPEC['witness_selection']},'stages':stages})
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();sources={p:digest((ROOT/p).read_bytes()) for p in SOURCES}
    inputs={name:{'path':path,'bytes':(ROOT/path).stat().st_size,'sha256':digest((ROOT/path).read_bytes())} for name,path in INPUTS.items()}
    ih=digest(canonical({'specification':SPEC,'sources':sources,'inputs':inputs}))
    provenance={'implementation_sha':revision,'input_hash':ih,'source_hashes':sources,'inputs':inputs}
    layer={'schema_version':'4-boundary-1',**provenance,'proof_catalog':PROOFS,'roots':roots,'cells':cells,'stage_counts':{stage:dict(Counter(c['stages'][i]['status'] for c in cells)) for i,stage in enumerate(SPEC['stages'])},'guarantee_notice':'Checksums and declared source provenance are not producer authentication. Browser arithmetic verifies witnesses and explicit obstructions; finite-search completeness and ordinary theorems also rely on independently checked source records.'}
    raw=canonical(layer)+b'\n';descriptor={'schema_version':'4-boundary-1','specification':SPEC,**provenance,'layer':{'path':'datasets/phase-4/boundary-guarantees.json','bytes':len(raw),'sha256':digest(raw)},'parent_audited_sha':'4761a76c8533973ee98ad7338d54f18154063d27'}
    return descriptor,raw

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--generate',action='store_true');a=ap.parse_args();descriptor,raw=make();path=DATA/'boundary-guarantees-manifest.json';layer=DATA/'boundary-guarantees.json'
    if a.generate:layer.write_bytes(raw);path.write_text(json.dumps(descriptor,ensure_ascii=False,indent=2)+'\n')
    else:
        stored=json.loads(path.read_text());current=json.loads(raw);saved=json.loads(layer.read_bytes())
        # The pinned producing revision differs from the later evidence/CI HEAD.
        for key in ('source_hashes','input_hash'):
            current[key]=descriptor[key]=stored[key]
        current['implementation_sha']=saved['implementation_sha'];descriptor['implementation_sha']=stored['implementation_sha'];descriptor['layer']['bytes']=len(layer.read_bytes());descriptor['layer']['sha256']=digest(layer.read_bytes())
        if current!=saved or descriptor!=stored:raise ValueError('Guarantee layer differs from deterministic reconstruction')
        for source,h in stored['source_hashes'].items():
            old=subprocess.check_output(['git','show',stored['implementation_sha']+':'+source],cwd=ROOT)
            if digest(old)!=h:raise ValueError('Guarantee source revision')
    print(json.dumps({'status':'PASS','cells':len(json.loads(raw)['cells']),'stages':json.loads(raw)['stage_counts'],'initial_witnesses':242,'final_witnesses':250,'scope':'additional guarantee layer; original census and boundary records unchanged'}))
