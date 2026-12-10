#!/usr/bin/env python3
"""Independent analytical-data replay, graph checks and accepted snapshot guards."""
import argparse,csv,gzip,io,hashlib,itertools,json,math,re,subprocess,sys
from collections import Counter,defaultdict
from pathlib import Path
import jsonschema
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from verification.search_checker import check as check_search
from verification.subject_contract import require,power,verify_witness

ACCEPTED='af2ab36af92ceed297762ea98f9c4294629a85b2'
LEDGERS=['research/references/references.csv','research/references/claims.csv','research/references/field-integration.csv']


def verify(out,check_revision=True):
    manifest=json.loads((out/'manifest.json').read_text());schema=json.loads((ROOT/'verification/phase3-data.schema.json').read_text())
    validator=jsonschema.Draft202012Validator(schema);rows={};total=0
    expected_hash=hashlib.sha256(json.dumps({'specification':manifest['specification'],'sources':manifest['source_hashes']},sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
    require(manifest['input_hash']==expected_hash,'Spec/source input binding')
    for entry in manifest['datasets']:
        data=gzip.decompress((out/entry['path']).read_bytes());require(hashlib.sha256(data).hexdigest()==entry['sha256'],'Dataset hash')
        values=[json.loads(line) for line in data.splitlines()];require(len(values)==entry['rows'],'Dataset row count');total+=len(values)
        require(len({r['record_id'] for r in values})==len(values),'Unique row IDs')
        for r in values:
            validator.validate(r)
            if 'input_hash' in r:require(r['input_hash']==manifest['input_hash'] and r['implementation_sha']==manifest['implementation_sha'],'Row provenance')
        flat=list(csv.DictReader(io.StringIO(gzip.decompress((out/entry['csv']).read_bytes()).decode())))
        require(len(flat)==len(values),'CSV row count')
        for a,b in zip(values,flat):
            for key in entry['fields']:
                val=a.get(key);expected=json.dumps(val,ensure_ascii=False,separators=(',',':')) if isinstance(val,(dict,list)) else '' if val is None else str(val)
                require(b[key]==expected,'CSV/JSONL exact round trip')
        rows[entry['id']]=values
    require(total==manifest['total_rows'],'Manifest total')
    for path,h in manifest['source_hashes'].items():
        require(not check_revision or hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h,'Current data input changed: '+path)
        if check_revision:
            b=subprocess.check_output(['git','show',manifest['implementation_sha']+':'+path],cwd=ROOT)
            require(hashlib.sha256(b).hexdigest()==h,'Implementation source binding: '+path)
    # Repeated multiplication and a boolean-array convolution do not use the
    # generator's pow/residue-set recurrence as the expected answer.
    for r in rows['power-residues']:
        expected=sorted({power(a,r['n'])%r['modulus'] for a in range(r['modulus'])})
        require(r['residues']==expected and r['residue_count']==str(len(expected)),'Power residue image')
    for r in rows['reachable-residues']:
        m=r['modulus'];flags=[False]*m;flags[0]=True
        for i in range(r['k']):
            nxt=[False]*m
            for old,yes in enumerate(flags):
                if yes:
                    for a in range(m):nxt[(old+(1 if i<r['p'] else -1)*power(a,r['n']))%m]=True
            flags=nxt
        expected=[i for i,yes in enumerate(flags) if yes]
        require(expected==r['residues'] and r['residue_count']==str(len(expected)),'Reachable residues')
    families=defaultdict(list)
    for r in rows['constant-fibers']:families[(r['n'],r['p'],r['q'],r['H'])].append(r)
    full={}
    for (n,p,q,H),data in families.items():
        counts=Counter();minimum={};sides=defaultdict(set);storage=defaultdict(set);attrs=defaultdict(Counter)
        for z in itertools.product(range(H+1),repeat=p+q):
            x,y=z[:p],z[p:];terms=[power(v,n)*(1 if i<p else -1) for i,v in enumerate(z)];c=sum(terms);counts[c]+=1
            ht=max(z);minimum[c]=min(ht,minimum.get(c,ht));a,b=tuple(sorted(x)),tuple(sorted(y));sides[c].add((a,b));storage[c].add(min((a,b),(b,a)) if p==q and c==0 else (a,b))
            values={'nonzero':any(z),'primitive':bool(z) and math.gcd(*z)==1,'nontrivial':not(c==0 and Counter(x)==Counter(y)),
                    'cancellation_reduced':not(set(x)&set(y)),'indecomposable':not any(sum(terms[i] for i in range(len(z)) if mask>>i&1)==0 for mask in range(1,2**len(z)-1))}
            for key,yes in values.items():attrs[c][key]+=yes
        require(set(counts)=={int(r['c']) for r in data},'Constant image full support')
        for r in data:
            c=int(r['c']);verify_witness(r['subject'],r['witness'])
            require(r['subject']['equation']=={'n':n,'p':p,'q':q,'c':r['c']} and r['subject']['height']==str(H),'Fiber Subject binding')
            require(max(int(v) for side in r['witness'] for v in side)==int(r['minimum_height']),'Minimum witness')
            require(r['count']==str(counts[c]) and r['minimum_height']==str(minimum[c]),'Fiber count/minimum')
            require(r['side_count']==str(len(sides[c])) and r['storage_count']==str(len(storage[c])),'Fiber quotient counts')
            require(all(r[f+'_count']==str(num) for f,num in attrs[c].items()),'Fiber classifications')
        full[(n,p,q,H)]=counts
    for r in rows['finite-solvability']:
        counts=full[(r['n'],r['p'],r['q'],r['H'])];num=str(counts[int(r['c'])])
        require(r['count']==r['lower']==r['upper']==num,'Finite count')
        require(r['existence']==('yes' if int(num) else 'no'),'Finite existence')
    for r in rows['image-growth']:
        counts=full[(r['n'],r['p'],r['q'],r['H'])];ks=sorted(counts)
        require(r['distinct_constants']==str(len(counts)) and r['density_denominator']=='41' and r['density_numerator']==str(sum(c in counts for c in range(-20,21))),'Image/density')
        require(r['largest_internal_gap']==str(max((b-a-1 for a,b in zip(ks,ks[1:])),default=0)),'Gap')
    for r in rows['fiber-frequency']:
        counts=full[(r['n'],r['p'],r['q'],r['H'])];require(r['constants_with_size']==str(sum(v==int(r['fiber_size']) for v in counts.values())),'Fiber frequency')
    for r in rows['constant-classes']:
        counts=full[(r['n'],r['p'],r['q'],r['H'])];selected=[(c,v) for c,v in counts.items() if c%r['modulus']==r['residue']]
        require(r['distinct_constants']==str(len(selected)) and r['tuple_count']==str(sum(v for c,v in selected)),'Residue-class distribution')
    for r in rows['search-results']:check_search(r,r['subject'],r['bounds'])
    raw={r['record_id']:r for r in rows['search-results']}
    for r in rows['search-pruning']:
        z=raw[r['raw_result_id']];require(r['count']==z['guarantee']['lower'] and r['examined']==z['examined'],'Search summary raw lookup')
    for r in rows['forward-cost']:
        values=list(map(int,r['input_tuple']));expected=sum(power(v,r['n'])*(1 if i<r['p'] else -1) for i,v in enumerate(values))
        require(str(expected)==r['c'] and abs(expected).bit_length()==r['output_bits'] and max(map(int.bit_length,values))==r['input_bits'],'Forward cost exact arithmetic')
    old=json.loads((ROOT/'datasets/phase-2/map.json').read_text())['cells']
    require([r['evidence'] for r in rows['accepted-map']]==[r['record'] for r in old],'Accepted guarantees retained exactly')
    # Seven new proof nodes and eight new claims coexist with an immutable
    # historical DAG. The union is checked, not an implicit mutual-proof cycle.
    oldgraph=json.loads((ROOT/'research/references/propositions.json').read_text())['nodes']
    newgraph=json.loads((ROOT/'research/references/phase3-propositions.json').read_text())['nodes'];nodes={r['id']:r for r in oldgraph+newgraph}
    require(len(nodes)==len(oldgraph)+len(newgraph),'Duplicate proof ID');done=set();active=set()
    def visit(k):
        require(k in nodes and k not in active,'Unknown/cyclic proof dependency')
        if k in done:return
        active.add(k)
        for parent in nodes[k]['dependencies']:visit(parent)
        active.remove(k);done.add(k)
    for k in nodes:visit(k)
    source_ids={r['reference_id'] for r in csv.DictReader((ROOT/'research/references/references.csv').open())}
    claims={r['claim_id']:r for r in csv.DictReader((ROOT/'research/references/claims.csv').open())}
    for node in newgraph:
        require(all(r in source_ids for r in node['source']),'Extension source ID')
        if node['id'].startswith('C'):require(node['id'] in claims,'Extension claim ledger')
    proofs=re.sub(r'^<a id=.*\n','',(ROOT/'research/theory/phase3-propositions.md').read_text(),flags=re.M)
    sections=re.findall(r'^## (T3[0-9]{2})：(.*?)\[(C[0-9]{3})\]\n(.*?)(?=^## |\Z)',proofs,re.M|re.S)
    require(len(sections)==7,'Phase 3 proof inventory')
    for tid,title,cid,body in sections:
        require(nodes[tid]['statement']==title.strip()+'\n'+body.strip(),'Stale Phase 3 proof ledger')
        require(nodes[cid]['dependencies']==[tid] and claims[cid]['notes']==tid,'Claim/proof trace')
    # Preserve all accepted mathematical engines, certificates, graph and data.
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only',ACCEPTED,'powersum','formal/Phase2.lean','formal/PowerSum.lean','datasets/phase-2','research/theory/phase2-propositions.md','research/references/propositions.json'],cwd=ROOT,text=True).splitlines()
    for path in paths:require((ROOT/path).read_bytes()==subprocess.check_output(['git','show',ACCEPTED+':'+path],cwd=ROOT),'Accepted asset altered: '+path)
    for path in LEDGERS:require((ROOT/path).read_bytes().startswith(subprocess.check_output(['git','show',ACCEPTED+':'+path],cwd=ROOT)),'Ledger prefix changed')
    return {'status':'PASS','rows':total,'datasets':len(rows),'fiber_families':len(full),'search_result_replays':len(raw),
            'preserved_assets':len(paths),'dependency_nodes_union':len(nodes),'independent_scope':'bounded exact replay; no new independent audit'}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=ROOT/'datasets/phase-3');ap.add_argument('--allow-uncommitted-preview',action='store_true');a=ap.parse_args()
    print(json.dumps(verify(a.data,not a.allow_uncommitted_preview)))
