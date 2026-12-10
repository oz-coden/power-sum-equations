"""Independent enumeration and provenance check for the additive guarantee layer.

No imports from the layer producer or browser validator. Historical records are
read directly, H5 boxes enumerated independently, and all witness transformations
are checked with arbitrary-precision integers.
"""
import copy,gzip,hashlib,itertools,json,subprocess
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'datasets/phase-4'
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def run():
    descriptor=json.loads((DATA/'boundary-guarantees-manifest.json').read_text());raw=(DATA/'boundary-guarantees.json').read_bytes();layer=json.loads(raw)
    if descriptor['schema_version']!='4-boundary-1' or layer['schema_version']!='4-boundary-1':raise ValueError('Layer version')
    if sha(raw)!=descriptor['layer']['sha256'] or len(raw)!=descriptor['layer']['bytes']:raise ValueError('Layer bytes/hash')
    sources=descriptor['source_hashes'];inputs=descriptor['inputs']
    if sha(canonical({'specification':descriptor['specification'],'sources':sources,'inputs':inputs}))!=descriptor['input_hash']:raise ValueError('Input hash')
    for p,h in sources.items():
        b=(ROOT/p).read_bytes();old=subprocess.check_output(['git','show',descriptor['implementation_sha']+':'+p],cwd=ROOT)
        if sha(b)!=h or old!=b:raise ValueError('Producer source revision')
    blobs={}
    for name,e in inputs.items():
        b=(ROOT/e['path']).read_bytes()
        if len(b)!=e['bytes'] or sha(b)!=e['sha256']:raise ValueError('Input bytes/hash')
        blobs[name]=b
    for k in ['implementation_sha','input_hash','source_hashes','inputs']:
        if layer[k]!=descriptor[k]:raise ValueError('Layer provenance')
    m=json.loads(blobs['primary_manifest']);e=next(e for e in m['datasets'] if e['id']=='finite-boundaries');original=[json.loads(s) for s in gzip.decompress(blobs['boundary']).splitlines()]
    for r in original:
        if r['implementation_sha']!=m['implementation_sha'] or r['input_hash']!=m['input_hash']:raise ValueError('Original row provenance')
    expected={(n,p,q,str(c)) for n in [2,3,4,6] for p in range(4) for q in range(4) if p+q<=4 for c in range(-5,6)}
    key=lambda r:(r['n'],r['p'],r['q'],r['c'])
    if len(original)!=572 or {key(r) for r in original}!=expected:raise ValueError('Original Subject coverage')
    byid={r['record_id']:r for r in original};bykey={key(r):r for r in original}
    refined=json.loads(blobs['refinement']);final=json.loads(blobs['final']);follow=json.loads(gzip.decompress(blobs['followup']))
    if final['parent_sha256']!=sha(blobs['refinement']) or refined['primary_boundary_sha256']!=e['sha256']:raise ValueError('Historical parents')
    changes=[None,{r['record_id']:r for r in refined['cells']},{r['record_id']:r for r in final['cells']}]
    expectedUnknown={r['record_id'] for r in original if r['global_existence']=='unknown'}
    for change in changes[1:]:
        if set(change)!=expectedUnknown:raise ValueError('Historical update coverage')
        for rid,r in change.items():
            if key(r)!=key(byid[rid]) or r['source_dataset_sha256']!=e['sha256']:raise ValueError('Historical Subject binding')
    nodes={n['id'] for p in ['propositions.json','phase3-propositions.json','phase4-propositions.json'] for n in json.loads((ROOT/'research/references'/p).read_text())['nodes']}
    if not set(layer['proof_catalog'])<=nodes:raise ValueError('Unknown proof reference')
    roots={r['node_id']:r for r in layer['roots']}
    if len(roots)!=len(layer['roots']) or len(roots)!=6:raise ValueError('Root coverage')
    def witness(w,subject,height=None):
        eq=subject['equation']
        if not isinstance(w,list) or len(w)!=2 or any(not isinstance(a,list) for a in w) or len(w[0])!=eq['p'] or len(w[1])!=eq['q']:raise ValueError('Witness shape')
        for v in sum(w,[]):
            if type(v) is not str or not v.isascii() or not v.isdecimal() or str(int(v))!=v:raise ValueError('Nonnegative exact witness')
            if height is not None and int(v)>int(height):raise ValueError('Witness height')
        if sum(int(v)**eq['n'] for v in w[0])-sum(int(v)**eq['n'] for v in w[1])!=int(eq['c']):raise ValueError('Witness arithmetic')
    for root in roots.values():
        if root['witness'] is not None:witness(root['witness'],root['subject'],root['height'])
        if root['kind']=='finite_search':
            i=int(root['source_refs'][0]['record_id'].split('/')[1]);result=follow['results'][i]
            if result['subject']!=root['subject'] or result['guarantee']['lower']!=root['count'] or root['witness']!=(result['solutions'][0] if result['solutions'] else None):raise ValueError('Search root binding')
    if roots['literature:R008-c3']['witness']!=final['literature_witness']:raise ValueError('Literature root')
    boxes={};initial_witnesses={}
    for n,p,q in sorted({k[:3] for k in expected}):
        counts=Counter()
        for z in itertools.product(range(6),repeat=p+q):
            c=str(sum(v**n for v in z[:p])-sum(v**n for v in z[p:]));counts[c]+=1;initial_witnesses.setdefault((n,p,q,c),[list(map(str,z[:p])),list(map(str,z[p:]))])
        boxes[n,p,q]=counts
    cells=layer['cells'];seen=set();allnodes=set(roots);status_counts=[Counter() for _ in range(3)];yes_counts=[0,0,0];kinds=Counter()
    for cell in cells:
        rid=cell['record_id'];r=byid[rid]
        if rid in seen:raise ValueError('Duplicate guarantee')
        seen.add(rid)
        # Explicit false-filter contract: a witness cannot silently use a different Subject.
        s=cell['subject'];eq=s['equation']
        if key(eq)!=key(r) or s['domain']!='nonnegative' or s['height'] is not None or s['quotient']!='ordered' or any(s['filters'].values()) or set(s['filters'])!={'nonzero','primitive','nontrivial','cancellation_reduced','indecomposable'}:raise ValueError('Guarantee Subject')
        if int(r['count'])!=boxes[r['n'],r['p'],r['q']][r['c']] or cell['initial_box']['ordered_count']!=r['count']:raise ValueError('Initial exact count')
        if len(cell['stages'])!=3:raise ValueError('Stage count')
        for i,step in enumerate(cell['stages']):
            stage=['initial','refined','final'][i];prev=cell['stages'][i-1] if i else None
            if step['stage']!=stage or step['node_id']!=rid+':'+stage or step['parent_id']!=(prev['node_id'] if prev else None) or step['node_id'] in allnodes:raise ValueError('History DAG')
            allnodes.add(step['node_id']);status_counts[i][step['status']]+=1;kinds[step['guarantee_kind']]+=1
            expectedState=r['global_existence'] if i==0 else changes[i][rid]['updated_global_existence'] if rid in changes[i] else prev['status']
            if step['status']!=expectedState or not set(step['proof_ids'])<=nodes:raise ValueError('State/proof')
            if prev and prev['status']!='unknown' and step['status']!=prev['status']:raise ValueError('Illegal established-state transition')
            if step['status']=='yes':
                witness(step['witness'],s,step['height']);yes_counts[i]+=1
                if i==0 and step['witness']!=initial_witnesses[key(r)]:raise ValueError('Deterministic H5 witness')
                if step['transformation']:
                    t=step['transformation'];source=roots[t['source_node']];w=copy.deepcopy(source['witness']);w[0]+=t['append_positive'];w[1]+=t['append_negative']
                    if t['swap']:w.reverse()
                    if w!=step['witness']:raise ValueError('Transformed witness')
            elif step['status']=='no':
                g=step['guarantee_kind'];c=int(r['c'])
                if g=='modular_obstruction':
                    if not step['local_obstruction_moduli']:raise ValueError('Missing modular certificate')
                    for mod in step['local_obstruction_moduli']:
                        image={0};power={pow(x,r['n'],mod) for x in range(mod)}
                        for sign,num in [(1,r['p']),(-1,r['q'])]:
                            for _ in range(num):image={(a+sign*b)%mod for a in image for b in power}
                        if c%mod in image:raise ValueError('Invalid modular obstruction')
                elif g=='sign_obstruction':
                    if not(r['p']==0 and c>0 or r['q']==0 and c<0):raise ValueError('Sign scope')
                elif g=='power_gap':
                    if not(r['n']==3 and r['p']==r['q']==1 and abs(c)==2):raise ValueError('Power gap scope')
                else:raise ValueError('Unknown absence guarantee')
            elif step['status']=='unknown':
                if step['finite_search']:
                    ref=step['finite_search'];root=roots[ref['source_node']];eq0=root['subject']['equation'];eq0=key(eq0)
                    if ref['swap']:eq0=(eq0[0],eq0[2],eq0[1],str(-int(eq0[3])))
                    if key(r)!=eq0 or root['count']!='0':raise ValueError('Finite miss incorrectly applied')
            else:raise ValueError('Unknown status')
    if len(cells)!=572 or len({c['record_id'] for c in cells})!=572:raise ValueError('Layer coverage')
    if status_counts!=[Counter(yes=242,no=298,unknown=32),Counter(yes=246,no=320,unknown=6),Counter(yes=250,no=320,unknown=2)]:raise ValueError('Stage totals')
    return {'status':'PASS','cells':572,'history_nodes':len(allnodes)-len(roots),'root_nodes':len(roots),'witnesses_by_stage':yes_counts,'stage_counts':[dict(c) for c in status_counts],'method':'independent H5 Cartesian enumeration, exact witnesses, modular/sign/gap scopes and historical record binding','guarantee_notice':'finite-search completeness is checked separately by the existing independent replay, not inferred from this browser layer'}
if __name__=='__main__':print(json.dumps(run()))
