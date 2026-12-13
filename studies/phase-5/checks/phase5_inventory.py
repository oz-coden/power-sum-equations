"""Recount frozen assets and generate a cross-phase, provenance-bound catalogue."""
import argparse,csv,gzip,hashlib,io,json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/phase-5'

def digest(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads((ROOT/p).read_text())
def write_json(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def types(v):return 'null' if v is None else 'boolean' if type(v) is bool else 'integer' if type(v) is int else 'approximate_float' if type(v) is float else 'string' if type(v) is str else 'array' if type(v) is list else 'object'
MEANING={'n':'degree; alias m in Phase 4','m':'common degree, not variable count','p':'number of positive terms','q':'number of negative terms','k':'total terms p+q','c':'exact integer constant (decimal string when large)','H':'finite upper height, never an infinite bound','count':'ordered preimage count unless explicit quotient says otherwise','side_count':'same-sign permutation orbits','storage_count':'storage representatives under the Subject contract','minimum_height':'minimum in the declared finite family, inspect minimum_scope','minimum_proven_height':'proved minimum under stated domain and scope, null means unavailable','minimum_known_height':'height of known witness; null is not zero','residue_count':'exact cardinality of the complete residue image','theory_count':'exact count predicted by the cited group/valuation formula','difference':'observed residue_count minus theory_count','prime_gcd':'gcd(degree, prime modulus minus one), only applicable at prime modulus','density_approx':'approximate visualization value; exact numerator/denominator are authoritative','density_numerator':'exact density numerator','density_denominator':'exact density denominator; not a sample count','input_hash':'generation specification/source digest','implementation_sha':'source commit used for generation, not current HEAD','record_id':'stable source-row identifier','proof_ids':'propositions providing the stated mathematical explanation','scope':'finite/global/local scope; inspect before inferring nonexistence','complete':'completion for the explicitly declared scope only','guarantee_kind':'exact/lower-bound/other explicit evidence kind','block':'declared discovery/holdout family; no statistical-independence guarantee','image_id':'lookup key into the hash-bound exact image pool','forward_seconds':'environment-dependent measured forward cost','inverse_seconds':'environment-dependent measured cost of the declared inverse task','total_seconds':'measured cost with components defined by the originating experiment','search_seconds':'solver cost; distinguish from total cost','reduction_approx':'candidate rejection fraction, not a speedup guarantee','minimum_positive_terms':'local positive-sum saturation threshold; null must not be interpreted as zero'}

def dataset_catalogue():
    result=[];summary={};pools={}
    for phase in [3,4]:
        rel=f'datasets/phase-{phase}/manifest.json';m=read(rel);total=0
        for entry in m['datasets']:
            path=f"datasets/phase-{phase}/"+entry['path'];compressed=(ROOT/path).read_bytes();body=gzip.decompress(compressed)
            if digest(body)!=entry['sha256'] or len(body)!=entry['bytes'] or len(compressed)!=entry['compressed_bytes']:raise ValueError(path+' digest or size')
            rows=[json.loads(s) for s in body.splitlines()];ids=[r['record_id'] for r in rows]
            if len(rows)!=entry['rows'] or len(ids)!=len(set(ids)):raise ValueError(path+' count or record IDs')
            fields={}
            for key in entry['fields']:
                vals=[r[key] for r in rows if key in r];fields[key]={'observed_json_types':sorted({types(v) for v in vals}),'present_rows':len(vals),'null_rows':sum(v is None for v in vals),'meaning':MEANING.get(key,'Source experiment field; retain exact source representation and consult linked experiment/data dictionary.')}
            bounds={}
            for key in ['m','n','p','q','k','H','modulus','c']:
                vals=[int(r[key]) for r in rows if type(r.get(key)) is int or (type(r.get(key)) is str and r[key].lstrip('-').isdigit())]
                if vals:bounds[key]={'minimum':str(min(vals)),'maximum':str(max(vals)),'distinct':len(set(vals))}
            item={'phase':phase,'id':entry['id'],'qualified_id':f"P{phase}:{entry['id']}",'path':path,'csv':f"datasets/phase-{phase}/"+entry.get('csv',''),'rows':len(rows),'sha256':entry['sha256'],'compressed_bytes':len(compressed),'manifest':rel,'manifest_sha256':digest((ROOT/rel).read_bytes()),'implementation_sha':m['implementation_sha'],'input_hash':m['input_hash'],'fields':fields,'parameter_ranges':bounds,'scope_values':sorted({str(r.get('scope','see source record')) for r in rows}),'guarantee_values':sorted({str(r.get('guarantee_kind',r.get('guarantee','see source record'))) for r in rows}),'first_record_id':ids[0],'last_record_id':ids[-1],'source':('experiments/phase3_data.py' if phase==3 else 'experiments/phase4_residues.py' if entry['id'].startswith('power-images-') else 'experiments/phase4_research.py'),'warning':'Rows across families/heights/derived summaries need not be independent. CSV and JSONL are alternate encodings, not additional experiments.'}
            if entry.get('image_pool'):
                pool=entry['image_pool'];pp=f"datasets/phase-{phase}/"+pool['path'];b=gzip.decompress((ROOT/pp).read_bytes());pr=[json.loads(s) for s in b.splitlines()]
                if digest(b)!=pool['sha256'] or len(pr)!=pool['rows']:raise ValueError('pool hash')
                pools[pp]={'path':pp,'rows':len(pr),'sha256':pool['sha256']};item['image_pool']=pools[pp]
            result.append(item);total+=len(rows)
        summary[f'phase{phase}']={'datasets':len(m['datasets']),'rows':total,'manifest_sha256':digest((ROOT/rel).read_bytes())}
    return result,summary,list(pools.values())

def classification(tid):
    if tid=='T410':return ['counterexample_to_versioned_literature_statement','exact_finite_calculation']
    if tid=='T412':return ['corrected_proposition','independent_derivation_from_known_results','novelty_unconfirmed']
    if tid in ['T211','T212','T213','T214']:return ['known_theorem_specialization_or_rederivation']
    if tid in ['T401','T402','T403','T404','T405','T406','T407','T408','T409','T411']:return ['known_results_integrated_for_project','ordinary_proof']
    if tid.startswith('T3'):return ['algorithmic_correctness_or_cost_proposition','ordinary_proof','novelty_unconfirmed']
    return ['project_systematization_or_independent_derivation','ordinary_proof','novelty_unconfirmed']


def facets(tid):
    existence={'T107','T108','T115','T202','T204','T205','T206','T207','T208','T213','T218'}
    obstruction={'T110','T111','T112','T113','T114','T116','T212','T214','T215','T216','T217','T218','T405'}
    counting={'T102','T103','T104','T105','T106','T116','T201','T202','T203','T207','T209','T211','T214','T215','T218','T401','T402','T403','T404','T406','T407','T408','T409'}
    labels=[]
    if tid in existence:labels.append('constructive_existence_or_propagation')
    if tid in obstruction:labels.append('conditional_nonexistence_or_necessary_condition')
    if tid in counting:labels.append('counting_or_set_structure')
    if tid in {'T301','T302','T303','T304','T305','T306'}:labels.append('finite_search_correctness_or_cost')
    return ';'.join(labels) or 'see precise statement'

def generate():
    datasets,summary,pools=dataset_catalogue();nodes=[];props=[]
    for f in ['propositions','phase3-propositions','phase4-propositions']:
        rel='research/references/'+f+'.json';ns=read(rel)['nodes'];nodes+=ns
        for n in ns:
            if not n['id'].startswith('T'):continue
            props.append({'proposition_id':n['id'],'statement':n['statement'],'assumptions':n.get('assumptions','See ordinary proof; retain original domain'),'target_solution_set':n.get('target_solution_set','See statement and assumptions'),'classification':';'.join(classification(n['id'])),'guarantee_facets':facets(n['id']),'evidence':n.get('evidence',''),'dependencies':';'.join(n.get('dependencies',[])),'references':';'.join(n.get('source',[])),'ordinary_proof_review':n.get('status','See accepted phase audit; no human peer-review claim'),'formal_verification':n.get('formal_verification','No general formalization claimed'),'computer_verification':n.get('computer_verification','See phase verification report'),'novelty':n.get('novelty','not established'),'registry':rel})
    if len({n['id'] for n in nodes})!=len(nodes):raise ValueError('Duplicate graph ID')
    guards=read('datasets/phase-4/boundary-guarantees.json');final=Counter(c['stages'][-1]['status'] for c in guards['cells'])
    def csvcount(p):return len(list(csv.DictReader((ROOT/p).open())))
    boxes=read('datasets/phase-1/complete-boxes.json') if (ROOT/'datasets/phase-1/complete-boxes.json').exists() else None
    inventory={'schema_version':'5','source_baseline':'30ebafa263148de6d1ba7dfdc0aa6a88b6f8aaec','accepted_merge':'77db92199a51b4156f501c6079980a1bf95c5be6','accepted_tree':'c43a476cb0da41b892141b7e93766eb5b1ce6ac6','propositions':len(props),'declaration_nodes':len(nodes),'references':csvcount('research/references/references.csv'),'claims':csvcount('research/references/claims.csv'),'inference_rules':len(read('research/references/inference-rules.json')['rules']),'complete_boxes':len(read('datasets/phase-1/comparison.json')['rows']),'known_solution_records':csvcount('datasets/known-solutions.csv'),'datasets':summary,'primary_manifest_rows':sum(s['rows'] for s in summary.values()),'image_pool_files':len(pools),'image_pool_rows':sum(p['rows'] for p in pools),'boundary_cells':len(guards['cells']),'boundary_stage_nodes':sum(len(c['stages']) for c in guards['cells']),'boundary_evidence_roots':len(guards['roots']),'boundary_final_statuses':dict(sorted(final.items())),'counting_policy':'Count primary manifest rows once; CSV and JSONL are encodings; image pools are deduplicated auxiliary dictionaries; boundary history nodes are guarantees, not independent parameter cells. Derived families overlap mathematically. No sum is a count of independent observations.','initial_reviewed_references':62,'new_bibliographic_leads':4}
    return inventory,props,datasets,pools

def main(check=False):
    inventory,props,datasets,pools=generate();outputs={'asset-inventory.json':inventory,'dataset-catalogue.json':{'schema_version':'5','datasets':datasets,'auxiliary_pools':pools}}
    for filename,obj in outputs.items():
        p=OUT/filename
        if check:
            if json.loads(p.read_text())!=obj:raise ValueError('Stale '+filename)
        else:write_json(p,obj)
    stream=io.StringIO();w=csv.DictWriter(stream,fieldnames=list(props[0]),lineterminator='\n');w.writeheader();w.writerows(props)
    if check:
        if (OUT/'proposition-catalogue.csv').read_text()!=stream.getvalue():raise ValueError('Stale proposition catalogue')
    else:(OUT/'proposition-catalogue.csv').write_text(stream.getvalue())
    return {'status':'PASS',**inventory}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');a=ap.parse_args();print(json.dumps(main(a.check),ensure_ascii=False))
