"""Phase 5 preservation, review-state, bilingual contract and catalogue checks.

This checker does not certify the general recurrence proof or novelty. It checks
exact historical bytes, metadata-only promotion and small explicit arithmetic.
"""
import csv,hashlib,io,json,re,subprocess
from itertools import product
from pathlib import Path
from .phase5_inventory import generate
ROOT=Path(__file__).resolve().parents[1]
BASE='30ebafa263148de6d1ba7dfdc0aa6a88b6f8aaec'
MERGE='77db92199a51b4156f501c6079980a1bf95c5be6'
TREE='c43a476cb0da41b892141b7e93766eb5b1ce6ac6'
ALLOWED={'README.md','research/README.md','.github/workflows/verify.yml','research/references/phase4-propositions.json','research/references/claims.csv','research/references/references.csv','research/references/field-integration.csv','verification/check_phase4_remediation_assets.py'}

def require(ok,msg):
    if not ok:raise ValueError(msg)
def old(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
def load(path):return json.loads((ROOT/path).read_text())
def check_review(review):
    require(type(review) is dict,'review object')
    expected={'result':'PASS','audited_sha':BASE,'audited_tree':TREE,'ordinary_proof':'independent_AI_evaluation_passed','finite_checks':'verified','source_correspondence':'confirmed','general_formal_proof':'not_performed','human_expert_review':'not_performed','mathematical_novelty':'unconfirmed','discovery_priority':'unconfirmed','author_inquiry':'not_performed'}
    require(all(type(review.get(k)) is str and review[k]==v for k,v in expected.items()),'review scope or type changed')
    require(review['audit_url']=='https://github.com/oz-coden/power-sum-equations/pull/5#issuecomment-7591590695','audit URL')
    require(review['independent_proof_and_code_url']=='https://github.com/oz-coden/power-sum-equations/pull/5#issuecomment-7591566725','independent evidence URL')

def check_promotion(before,after):
    require({n['id'] for n in before}=={n['id'] for n in after},'graph ID set changed')
    for b,a in zip(before,after):
        require(b['id']==a['id'],'node order changed')
        if b['id'] in ['T412','C121']:
            require(a['status']=='verified_supplement_independent_AI_evaluation_passed','promotion status')
            require({k:v for k,v in a.items() if k not in ['status','independent_review']}=={k:v for k,v in b.items() if k!='status'},'mathematical node content changed')
            check_review(a['independent_review'])
        else:require(a==b,'unrelated graph node changed')

def check_contract(notes,contract):
    require(contract['p']=='prime' and contract['k']=='integer >=1' and contract['e']=='integer >=k+1' and contract['I0']=='1','theorem assumptions')
    require(contract['unique_exception']=={'p':2,'k':2,'e':3,'difference':-1},'exception')
    require(contract['degree_zero_included'] is False and contract['optimal_pairwise_start_claim'] is False and contract['lower_exponent_classification_claim'] is False,'scope flags')
    equations=[]
    for text in notes:
        numbered={}
        for block in re.findall(r'\$\$(.*?)\$\$',text,re.S):
            tag=re.search(r'\\tag\{([1-7])\}',block)
            if tag:
                normal=re.sub(r'\\text\{[^}]*\}','',block)
                normal=re.sub(r'\s+','',normal).replace('.\\tag','\\tag').replace('.\\end','\\end')
                numbered[tag[1]]=normal
        require(set(numbered)==set('1234567'),'bilingual numbered equation coverage')
        equations.append(numbered)
    require(equations[0]==equations[1],'bilingual mathematical formulas differ')

def check_presets(presets,catalogue):
    require(type(presets) is list and len(presets)==10,'preset count')
    require(len({p['id'] for p in presets})==len(presets),'duplicate preset ID')
    entries={(d['phase'],d['id']):d for d in catalogue}
    for p in presets:
        require(type(p['phase']) is int and p['phase'] in [3,4],'phase type')
        v=p['view'];d=entries.get((p['phase'],v['dataset']));require(d is not None,'unknown dataset')
        for field in ['x','y','z','sort']:require(v[field] in d['fields'],'unknown field')
        require(not v['series'] or v['series'] in d['fields'],'unknown series')
        require(set(v['filters'])<=set(d['fields']),'unknown filter')
        q=v['provenance'];require(q['dataset']==d['id'] and q['dataset_sha256']==d['sha256'] and type(q['rows']) is int and q['rows']==d['rows'] and q['implementation_sha']==d['implementation_sha'] and q['input_hash']==d['input_hash'],'stale provenance')
        from urllib.parse import unquote
        require(p['url'].startswith(f"../analysis/?phase={p['phase']}#") and json.loads(unquote(p['url'].split('#',1)[1]))==v,'link/view mismatch')

def check():
    for rev in [BASE,MERGE]:require(subprocess.check_output(['git','rev-parse',rev+'^{tree}'],cwd=ROOT,text=True).strip()==TREE,'acceptance tree mismatch')
    tracked=subprocess.check_output(['git','ls-tree','-r','-z',BASE],cwd=ROOT).split(b'\0');unchanged=[];changed=[];frozen_digests={}
    for item in filter(None,tracked):
        meta,path=item.split(b'\t',1);path=path.decode();p=ROOT/path;require(p.is_file(),'missing audited file '+path)
        # Git object identity checks the exact bytes, not modification timestamps.
        current=subprocess.check_output(['git','hash-object','--',path],cwd=ROOT,text=True).strip();expected=meta.decode().split()[2]
        if current!=expected:require(path in ALLOWED,'unexpected audited change '+path);changed.append(path)
        else:unchanged.append(path)
        if path.startswith(('datasets/','powersum/','formal/','analysis/','verification/evidence/','research/theory/')):
            require(current==expected,'protected mathematics/implementation changed '+path);frozen_digests[path]=expected
    graphpath='research/references/phase4-propositions.json';before=json.loads(old(graphpath))['nodes'];after=load(graphpath)['nodes'];check_promotion(before,after)
    history=load('research/phase-5/status-history.json');require(history['before_nodes']==[n for n in before if n['id'] in ['T412','C121']],'historical node record');require(history['after_nodes']==[n for n in after if n['id'] in ['T412','C121']],'current node record');check_review(history['review'])
    for filename in ['references.csv','field-integration.csv']:
        rel='research/references/'+filename;require((ROOT/rel).read_bytes().startswith(old(rel)),'ledger prefix '+filename)
    rel='research/references/claims.csv';b=list(csv.DictReader(io.StringIO(old(rel).decode())));a=list(csv.DictReader((ROOT/rel).open()))
    require(len(a)==len(b)==121 and a[:-1]==b[:-1] and b[-1]['claim_id']=='C121','claim history')
    require(history['before_claim']==b[-1] and history['after_claim']==a[-1],'claim promotion history')
    require({k:v for k,v in a[-1].items() if k not in ['verification','uncertainty','notes']}=={k:v for k,v in b[-1].items() if k not in ['verification','uncertainty','notes']},'claim mathematics changed')
    status=load('research/theory/proposition-status.json')['propositions']['T412'];check_review(status)
    require(status['historical_proof_sha256']==hashlib.sha256(old(status['historical_proof'])).hexdigest(),'proof hash')
    inventory,props,cat,pools=generate();require((inventory['propositions'],inventory['declaration_nodes'],inventory['claims'],inventory['references'])==(56,186,121,66),'inventory contracts')
    require(len(load('datasets/phase-1/comparison.json')['rows'])==48,'48 complete boxes')
    check_presets(load('research/phase-5/view-presets.json')['presets'],cat)
    note=ROOT/'research/notes/power-residue-recurrence';contract=json.loads((note/'theorem-contract.json').read_text());check_contract([(note/f'note.{lang}.md').read_text() for lang in ['en','ja']],contract)
    build=load('research/notes/power-residue-recurrence/build-manifest.json')
    for filename,expected in build['artifact_sha256'].items():require(hashlib.sha256((note/filename).read_bytes()).hexdigest()==expected,'stale note artifact '+filename)
    require(build['assessment']=='editorial rendering and mathematical-text comparison, not general formal proof','PDF scope')
    sources=load('research/notes/power-residue-recurrence/source-inspection.json');require(sources['public_zenodo_versions']['total']==1 and sources['public_zenodo_versions']['journal_and_zenodo_pdf_bytes_equal'] is True,'source/version check')
    ts=load('research/phase-5/research-tracks.json')['tracks'];require({t['id'] for t in ts}=={f'R{i}' for i in range(1,7)},'research tracks')
    for t in ts:require(all(t.get(k) for k in ['questions','existing','dependencies','next_experiment','acceptance','resource_budget','unknowns']) and t['blocking_other_tracks'] is False,'track content')
    valid=[z for z in product(range(9),repeat=4) if (z[0]**3-sum(t**3 for t in z[1:])-4)%9==0]
    require(len(valid)==81 and all(z[0]%3==1 and all(t%3==2 for t in z[1:]) for z in valid),'cubic mod9 handoff')
    workflow=(ROOT/'.github/workflows/verify.yml').read_text();require('verification/run_phase5.py' in workflow and 'verification/browser_boundary4.py' in workflow and 'verification/browser_phase5.py' in workflow,'CI retained and extended')
    return {'status':'PASS','baseline_sha':BASE,'merge_sha':MERGE,'accepted_tree':TREE,'audited_paths':len(unchanged)+len(changed),'unchanged_files':len(unchanged),'intentional_metadata_or_navigation_changes':changed,'protected_math_code_data_evidence_files':len(frozen_digests),'protected_file_git_blobs':frozen_digests,'ordinary_proof_body_unchanged':True,'propositions':56,'declaration_nodes':186,'known_records':27,'complete_boxes':48,'data_rows':160250,'cubic_mod9_checked':6561,'cubic_mod9_admissible':81,'bilingual_equations':7,'general_formal_proof_claimed':False,'human_expert_review_claimed':False}
if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False))
