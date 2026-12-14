"""Rebuild the viewer catalogue from dataset manifests and typed rows."""
import argparse,gzip,hashlib,json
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

def main(check=False):
    datasets,_,pools=dataset_catalogue()
    obj={'schema_version':'5','datasets':datasets,'auxiliary_pools':pools}
    path=OUT/'dataset-catalogue.json'
    if check:
        if json.loads(path.read_text())!=obj:raise ValueError('Stale dataset catalogue')
    else:write_json(path,obj)
    return {'status':'PASS','datasets':len(datasets)}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');a=ap.parse_args();print(json.dumps(main(a.check),ensure_ascii=False))
