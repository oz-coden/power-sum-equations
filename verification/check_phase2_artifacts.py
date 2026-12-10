#!/usr/bin/env python3
"""Validate saved v2 catalogue, displays, proof traces, schemas and provenance."""
import csv,hashlib,json,re,subprocess
from pathlib import Path
import jsonschema
from .map_checker import check as map_check
from .view_checker import check as view_check
from .dependencies import validate_review,impact,IMPACT_ROOTS
from .local_v2_checker import check as local_check
from .inference_checker import check as inference_check
from .subject_contract import require

ROOT=Path(__file__).resolve().parents[1]


def main():
    data=ROOT/'datasets/phase-2'
    schemas={name:json.loads((ROOT/'verification'/name).read_text()) for name in ['subject-v2.schema.json','condition-v2.schema.json','map-record-v2.schema.json']}
    for schema in schemas.values():jsonschema.Draft202012Validator.check_schema(schema)
    subject_validator=jsonschema.Draft202012Validator(schemas['subject-v2.schema.json'])
    cert_validator=jsonschema.Draft202012Validator(schemas['condition-v2.schema.json'])
    map_validator=jsonschema.Draft202012Validator(schemas['map-record-v2.schema.json'])
    metadata=json.loads((data/'metadata.json').read_text());commit=metadata['implementation_commit']
    require(re.fullmatch('[0-9a-f]{40}',commit) is not None,'Implementation revision')
    for path,digest in metadata['source_sha256'].items():
        target=(ROOT/path).resolve();require(target.is_relative_to(ROOT),'Hash path')
        migrated = {'verification/dependencies.py', 'verification/check_phase2_artifacts.py',
                    'verification/test_dependency_remediation.py', '.github/workflows/verify.yml',
                    'research/references/references.csv', 'research/references/claims.csv',
                    'research/references/field-integration.csv'}
        if path not in migrated:
            require(hashlib.sha256(target.read_bytes()).hexdigest()==digest,'Current v2 source changed: '+path)
        historical=subprocess.check_output(['git','show',commit+':'+path],cwd=ROOT)
        require(hashlib.sha256(historical).hexdigest()==digest,'Recorded revision does not contain the recorded source: '+path)
    records=json.loads((data/'map.json').read_text())['cells'];seen=set();claims=0
    for cell in records:
        require(cell['cell_id'] not in seen,'Duplicate cell ID');seen.add(cell['cell_id'])
        require(cell['history'] and cell['history'][-1]['implementation_commit']==commit,'Cell history revision')
        r=cell['record'];subject_validator.validate(r['subject']);map_validator.validate(r)
        claims+=map_check(r)['claims_checked']
    require(len(records)==46,'Initial catalogue size')
    views=members=0
    for file in sorted((data/'views').glob('*.json')):
        v=json.loads(file.read_text());view_check(v);require(v['schema_version']=='2','View semantics')
        require(len(v['cells'])==len(v['y_values']),'View row count')
        table=[line.strip() for line in file.with_suffix('.md').read_text().splitlines() if line.startswith('|')]
        require(len(table)==len(v['y_values'])+2,'Markdown row count')
        require([x.strip() for x in table[0].split('|')[1:-1]]==[v['y_axis']+' / '+v['x_axis'],*map(str,v['x_values'])],'Markdown axis labels')
        for rowno,(yy,row) in enumerate(zip(v['y_values'],v['cells'])):
            require(len(row)==len(v['x_values']),'View column count')
            labels=[x.strip() for x in table[rowno+2].split('|')[1:-1]]
            require(labels==[str(yy),*[c['display'] for c in row]],'Markdown symbols differ from data')
            for xx,cell in zip(v['x_values'],row):
                expected={**v['fixed'],v['x_axis']:xx,v['y_axis']:yy}
                if not cell['members']:
                    require(cell.get('status')=='out_of_scope' and expected.get('k',0)<expected.get('q',0),'Unjustified omitted cell');continue
                for r in cell['members']:
                    map_validator.validate(r);map_check(r);s=r['subject'];e=s['equation']
                    actual={**e,'c':int(e['c']),'k':e['p']+e['q']}
                    require(all(actual[k]==z for k,z in expected.items()),'Hidden parameter/axis mismatch')
                    require(s['domain']==v['domain'] and s['quotient']==v['quotient'] and (None if s['height'] is None else int(s['height']))==v['height'],'View scope mismatch')
                    require(all(s['filters'][k]==v['filters'].get(k,False) for k in s['filters']),'View predicate mismatch');members+=1
                if v['split_quantifier']:
                    k=expected['k'];splits={(r['subject']['equation']['p'],r['subject']['equation']['q']) for r in cell['members']}
                    require(splits=={(p,k-p) for p in range(k+1)},'Missing sign split')
                    states=[r['existence'] for r in cell['members']]
                    if v['split_quantifier']=='exists_split':state='yes' if 'yes' in states else 'no' if all(z=='no' for z in states) else 'unknown'
                    else:state='no' if 'no' in states else 'yes' if all(z=='yes' for z in states) else 'unknown'
                    require(cell['existence']==state and cell['display']=={'yes':'可','no':'不可','unknown':'？'}[state] and cell['cardinality_aggregated'] is False,'Quantifier/cardinality mismatch')
                else:require(len(cell['members'])==1 and cell['display']==cell['members'][0]['display'],'Cell symbol mismatch')
        views+=1
    require(views==7,'Initial view size')
    proofs=locals_count=0
    for path in sorted((data/'certificates').glob('*.json')):
        r=json.loads(path.read_text());cert_validator.validate(r['certificate']);require(inference_check(r['certificate'],r['expected_subject'])==r['verification'],'Inference verdict');proofs+=1
    for path in sorted((data/'local').glob('*.json')):
        r=json.loads(path.read_text());cert_validator.validate(r['certificate']);require(local_check(r['certificate'],r['request'])==r['verification'],'Local verdict');locals_count+=1
    require((proofs,locals_count)==(19,4),'Proof artifact sizes')
    graph=json.loads((ROOT/'research/references/propositions.json').read_text());by={n['id']:n for n in graph['nodes']}
    require(len(by)==len(graph['nodes'])==137,'Dependency IDs')
    required={'id','statement','assumptions','conclusion','families','target_solution_set','dependencies','proof_method','source','evidence','formal_verification','computer_verification','novelty','counterexamples'}
    with (ROOT/'research/references/references.csv').open() as f:refs={r['reference_id'] for r in csv.DictReader(f)}
    for node in by.values():
        require(required<=set(node) and all(node[k] for k in required-{'dependencies','source','counterexamples'}),'Incomplete proposition')
        require(all(ref in refs for ref in node['source']),'Proposition reference')
        require(all(dep in by for dep in node['dependencies']),'Missing proof dependency')
    done=set();active=set()
    def visit(key):
        require(key not in active,'Cyclic proof dependency')
        if key in done:return
        active.add(key)
        for dep in by[key]['dependencies']:visit(dep)
        active.remove(key);done.add(key)
    for key in by:visit(key)
    bad={'C001'}
    while True:
        more=bad|{key for key,n in by.items() if set(n['dependencies'])&bad}
        if more==bad:break
        bad=more
    require(sorted(bad)==metadata['invalidation_example']['affected'],'Dependency impact mismatch')
    validate_review()
    recorded=json.loads((data/'dependency-impact.json').read_text())
    require(recorded=={k:impact([k]) for k in IMPACT_ROOTS},'Artifact reverse-dependency index mismatch')
    dependency_baseline=json.loads((data/'dependency-remediation-before.json').read_text())
    dependency_audited='0daec6a9127ff7c109af07e599b97b0e05663052'
    require(dependency_baseline['checked_sha']==dependency_audited and dependency_baseline['working_tree_dirty'] is False,'Residual finding baseline')
    for path,digest in dependency_baseline['selected_input_sha256'].items():
        historical=subprocess.check_output(['git','show',dependency_audited+':'+path],cwd=ROOT)
        require(hashlib.sha256(historical).hexdigest()==digest,'Residual baseline input hash')
    require(all(not v['references'] for v in dependency_baseline['map_impacts'][:-1]) and not dependency_baseline['view_impacts'],'Residual M01 reproduction')
    require(dependency_baseline['unknown_ID_review']=={'T999を用いる。':'accepted','T999 を用いる。':'rejected'},'N-L01 reproduction')
    baseline=json.loads((data/'remediation-before.json').read_text())
    audited='15909dcffbc8fdacf714c252369e6d70493896c5'
    require(baseline['checked_sha']==audited and baseline['working_tree_dirty'] is False,'Audited counterexample baseline')
    for path,digest in baseline['selected_input_sha256'].items():
        historical=subprocess.check_output(['git','show',audited+':'+path],cwd=ROOT)
        require(hashlib.sha256(historical).hexdigest()==digest,'Audited baseline input hash')
    require(baseline['H01']['reported_count']=='1002001' and baseline['H01']['checker_accepts'] is True,'H01 original reproduction')
    require([v['result'] for v in baseline['H02']]==['yes','no'] and baseline['H03']['existence']=='no','H02/H03 original reproduction')
    require(baseline['H04']['nonempty_condition_explicit'] is False and all(baseline['M02']['invalid_records_accepted'].values()),'H04/M02 original reproduction')
    require(baseline['L01']['unknown_reason']=='open_in_cited_literature','L01 original reproduction')
    with (ROOT/'research/references/field-integration.csv').open() as f:integrated=list(csv.DictReader(f))
    require(len(integrated)==len(refs)>=50 and {r['reference_id'] for r in integrated}==refs,'Reference integration coverage')
    print(json.dumps({'status':'PASS','map_cells':len(records),'map_claims':claims,'views':views,'view_member_records':members,'inference_certificates':proofs,'local_certificates':locals_count,
                      'dependency_nodes':len(by),'integrated_references':len(refs),'schemas':len(schemas),'source_hashes':len(metadata['source_sha256'])}))


if __name__=='__main__':main()
