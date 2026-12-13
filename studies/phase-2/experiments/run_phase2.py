"""Generate a small initial catalogue and proof examples; no unknown-region search."""
import argparse,hashlib,json,platform,subprocess
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(ROOT))
from powersum.v2 import Equation as E,Subject as S
from powersum.maps import query,invalidate_dependents
from powersum.map_views import slice_map,markdown
from powersum.local_v2 import request_for,generate
from experiments.phase2_examples import examples
from verification.map_checker import check as check_map
from verification.view_checker import check as check_view
from verification.dependencies import impact,validate_review,IMPACT_ROOTS
from verification.inference_checker import check as check_inference
from verification.local_v2_checker import check as check_local


def subjects():
    out=[S(E(0,0,0)),S(E(0,0,0,1)),S(E(0,1,0,1)),S(E(0,1,0,0)),S(E(0,1,1)),S(E(0,1,1),0),
         S(E(1,1,1,-3)),S(E(1,2,0,3)),S(E(1,2,0,3,'positive')),S(E(1,2,0)),S(E(1,2,0),nonzero=True),S(E(1,0,2,-3)),
         S(E(2,1,1)),S(E(2,1,1,0,'positive')),S(E(2,1,1),primitive=True),S(E(2,1,1),nonzero=True),S(E(2,1,1),cancellation_reduced=True),
         S(E(2,1,1,2)),S(E(2,1,1,1)),S(E(2,1,1,1,'positive')),S(E(2,1,1,4)),S(E(2,1,1,4,'positive')),S(E(2,1,1,9)),S(E(2,1,1,9,'positive')),S(E(2,1,1,-3)),
         S(E(2,2,1)),S(E(2,2,1),primitive=True),S(E(2,2,1),5),S(E(2,4,0,7)),S(E(2,4,1,-17)),
         S(E(3,2,1,0,'positive')),S(E(3,2,1)),S(E(3,2,1),nonzero=True),S(E(3,2,1),primitive=True),S(E(3,2,1),quotient='side',primitive=True),S(E(3,2,1),nonzero=True,cancellation_reduced=True),
         S(E(3,3,0,4)),S(E(4,3,1,0,'positive'),primitive=True),S(E(5,4,1,0,'positive')),S(E(5,4,1,0,'positive'),primitive=True),
         S(E(6,5,1)),S(E(6,5,1),primitive=True),S(E(6,5,1,0,'positive')),S(E(6,5,1,0,'positive'),8),S(E(6,5,1),3),S(E(6,5,1),primitive=True,cancellation_reduced=True)]
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output-dir',type=Path,default=ROOT/'datasets/phase-2');args=ap.parse_args();out=args.output_dir;out.mkdir(parents=True,exist_ok=True)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    previous_dir=out if (out/'map.json').exists() else ROOT/'datasets/phase-2'
    previous=json.loads((previous_dir/'map.json').read_text())['cells'] if (previous_dir/'map.json').exists() else []
    previous_by={cell['cell_id']:cell for cell in previous}
    audited='15909dcffbc8fdacf714c252369e6d70493896c5'
    comparison_by={c['cell_id']:c for c in json.loads(subprocess.check_output(['git','show',audited+':datasets/phase-2/map.json'],cwd=ROOT,text=True))['cells']}
    comparison_paths=subprocess.check_output(['git','ls-tree','-r','--name-only',audited,'datasets/phase-2/views'],cwd=ROOT,text=True).splitlines()
    comparison_views={Path(p).name:json.loads(subprocess.check_output(['git','show',audited+':'+p],cwd=ROOT,text=True)) for p in comparison_paths if p.endswith('.json')}
    critical=[*sorted((ROOT/'powersum').glob('*.py')),*sorted((ROOT/'verification').glob('*v2*.py')),ROOT/'verification/subject_contract.py',ROOT/'verification/inference_checker.py',ROOT/'verification/map_checker.py',Path(__file__),ROOT/'experiments/phase2_examples.py',ROOT/'research/references/propositions.json']
    # Historical-data checking and raw JSON parsers are also trusted inputs.
    critical.extend([*sorted((ROOT/'verification').glob('*.py')),*sorted((ROOT/'research/theory').glob('*.md')),*sorted((ROOT/'formal').glob('*.lean')),
                     ROOT/'research/references/dependency-review.csv',ROOT/'research/references/inference-rules.json',
                     ROOT/'datasets/phase-2/remediation-before.json',
                     ROOT/'datasets/phase-2/dependency-remediation-before.json',
                     ROOT/'requirements-validation.txt',*sorted((ROOT/'operations').glob('*.py')),
                     ROOT/'powersum/model.py',ROOT/'verification/certificate_checker.py',ROOT/'datasets/known-solutions.csv',ROOT/'research/references/references.csv',ROOT/'research/references/claims.csv',ROOT/'research/references/field-integration.csv',*sorted((ROOT/'verification').glob('*v2.schema.json'))])
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(critical))}
    for path,digest in hashes.items():
        committed=subprocess.check_output(['git','show',commit+':'+path],cwd=ROOT)
        if hashlib.sha256(committed).hexdigest()!=digest:raise RuntimeError('Commit generation inputs first: '+path)
    records=[]
    for index,s in enumerate(subjects(),1):
        r=query(s);check_map(r)
        identifier=f'MAP{index:03d}';old=previous_by.get(identifier)
        history=[] if old is None else list(old['history'])
        if not history or history[-1]['implementation_commit']!=commit or old['record']!=r:
            history.append({'date':'2026-12-08','event':'audit corrections and regeneration' if old else 'initial v2 catalogue','implementation_commit':commit})
        records.append({'cell_id':identifier,'record':r,'history':history})
    (out/'map.json').write_text(json.dumps({'schema_version':'2','cells':records},ensure_ascii=False,indent=2)+'\n')
    views=[('degree-variables',slice_map('n','k',[0,1,2,3,4,6],[0,1,2,3,4],fixed={'q':1,'c':0})),
           ('positive-negative',slice_map('p','q',[0,1,2,3],[0,1,2,3],fixed={'n':3,'c':0})),
           ('degree-constant',slice_map('n','c',[0,1,2,3],[-2,-1,0,1,2,3,4],fixed={'p':1,'q':1})),
           ('variables-constant',slice_map('k','c',[0,1,2,3,4],[-1,0,1,2,3],fixed={'n':2,'q':0})),
           ('degree-positive',slice_map('n','p',[1,2,3,4],[0,1,2,3],fixed={'q':1,'c':1})),
           ('exists-sign-split',slice_map('n','k',[0,1,2,3],[0,1,2,3],fixed={'c':0},split_quantifier='exists_split')),
           ('all-sign-splits',slice_map('n','k',[0,1,2,3],[0,1,2,3],fixed={'c':0},split_quantifier='all_splits'))]
    viewdir=out/'views';viewdir.mkdir(exist_ok=True)
    for name,view in views:
        check_view(view)
        for row in view['cells']:
            for cell in row:
                for member in cell['members']:check_map(member)
        (viewdir/(name+'.json')).write_text(json.dumps(view,ensure_ascii=False,indent=2)+'\n')
        (viewdir/(name+'.md')).write_text('# '+name+'\n\n固定条件: `'+json.dumps(view['fixed'])+'`; domain='+view['domain']+'; quotient='+view['quotient']+'; height=global; split_quantifier='+str(view['split_quantifier'])+'.\n\n'+markdown(view))
    deltas=[]
    for cell in records:
        if cell['cell_id'] not in comparison_by:continue
        before=comparison_by[cell['cell_id']]['record'];after=cell['record']
        deltas.append({'cell_id':cell['cell_id'],'changed_record_fields':sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k) or (k in before)!=(k in after)),
                       'before':{k:before[k] for k in ['existence','guarantee','display']},'after':{k:after[k] for k in ['existence','guarantee','display']}})
    comparison={'implementation_commit':commit,'baseline_commit':audited,'reason':'Phase 2 audit corrections; metadata and guard contracts updated',
                'map_cells':deltas,'map_guarantees_unchanged':all(d['before']==d['after'] for d in deltas),
                'view_symbols_unchanged':all(name+'.json' not in comparison_views or
                    [[c['display'] for c in row] for row in comparison_views[name+'.json']['cells']]==[[c['display'] for c in row] for row in view['cells']] for name,view in views),
                'scope':'saved catalogue comparison only; previously false out-of-catalogue guarantees are corrected, not retained'}
    (out/'remediation-changes.json').write_text(json.dumps(comparison,ensure_ascii=False,indent=2)+'\n')
    certdir=out/'certificates';certdir.mkdir(exist_ok=True)
    proofs=examples()
    for name,cert in proofs.items():
        external=cert['nodes'][-1]['subject'];verdict=check_inference(cert,external)
        (certdir/(name+'.json')).write_text(json.dumps({'expected_subject':external,'certificate':cert,'verification':verdict},ensure_ascii=False,indent=2)+'\n')
    localdir=out/'local';localdir.mkdir(exist_ok=True)
    local_subjects=[('degree-zero-nonzero',S(E(0,1,0,1),nonzero=True),3),('empty-primitive',S(E(2,0,0),primitive=True),3),
                    ('three-cubes-obstruction',S(E(3,3,0,4)),9),('sixth-primitive-bounded',S(E(6,5,1),3,primitive=True),7)]
    for name,s,m in local_subjects:
        req=request_for(s,m);cert=generate(req);verdict=check_local(cert,req)
        (localdir/(name+'.json')).write_text(json.dumps({'request':req,'certificate':cert,'verification':verdict},indent=2)+'\n')
    validate_review()
    (out/'dependency-impact.json').write_text(json.dumps({k:impact([k],data_dir=out) for k in IMPACT_ROOTS},ensure_ascii=False,indent=2)+'\n')
    graph=json.loads((ROOT/'research/references/propositions.json').read_text());affected=invalidate_dependents(graph['nodes'],['C001'])
    metadata={'schema_version':'2','executed_at_utc':datetime.now(timezone.utc).isoformat(),'implementation_commit':commit,'source_sha256':hashes,'python':platform.python_version(),
              'map_cells':len(records),'views':len(views),'inference_certificates':len(proofs),'local_certificates':len(local_subjects),'dependency_nodes':len(graph['nodes']),
              'invalidation_example':{'disabled':'C001','affected':affected},'random_seed':None,'cloud_resources_used':False,'measured_cloud_cost':'0',
              'scope':'initial theorem catalogue and small reference examples; no exhaustive parameter coverage or large unknown-region search'}
    (out/'metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in metadata.items() if k not in ['source_sha256','invalidation_example']},ensure_ascii=False))


if __name__=='__main__':main()
