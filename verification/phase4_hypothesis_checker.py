"""Semantic checks of hypothesis evidence, separate from its ledger generator."""
import gzip,hashlib,json,statistics,subprocess
from collections import defaultdict,Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def check(ledger=None):
    ledger=ledger if ledger is not None else json.loads((ROOT/'research/conjectures/phase4-hypotheses.json').read_text())
    items=ledger['hypotheses'];by={}
    for h in items:
        if h['id'] in by:raise ValueError('Duplicate hypothesis')
        by[h['id']]=h
    if set(by)!={f'H{i}' for i in range(401,413)}:raise ValueError('Hypothesis coverage')
    root=ROOT/'datasets/phase-4';manifest=json.loads((root/'manifest.json').read_text());entries={e['id']:e for e in manifest['datasets']};cache={}
    def load(name):
        if name not in cache:
            raw=gzip.decompress((root/entries[name]['path']).read_bytes())
            if hashlib.sha256(raw).hexdigest()!=entries[name]['sha256']:raise ValueError('Evidence hash')
            cache[name]=[json.loads(s) for s in raw.splitlines()]
        return cache[name]
    for h in items:
        if h['implementation_sha']!=manifest['implementation_sha'] or h['dataset_input_hash']!=manifest['input_hash']:raise ValueError('Hypothesis provenance')
        for source in h['discovery_data']:
            if source['dataset_id'] not in entries or source['dataset_sha256']!=entries[source['dataset_id']]['sha256']:raise ValueError('Hypothesis dataset reference')
            ids={r['record_id'] for r in load(source['dataset_id'])}
            if not set(source['record_ids'])<=ids:raise ValueError('Unknown evidence record')
    # Freeze unaffected mathematical hypotheses and every original history entry.
    audited=json.loads(subprocess.check_output(['git','show','4761a76c8533973ee98ad7338d54f18154063d27:research/conjectures/phase4-hypotheses.json'],cwd=ROOT,text=True))
    for old in audited['hypotheses']:
        current=by[old['id']]
        if old['id'] not in ['H409','H411'] and current!=old:raise ValueError('Unrelated hypothesis changed')
        if current['history'][:len(old['history'])]!=old['history']:raise ValueError('Original history changed')
    groups=defaultdict(dict)
    for r in load('cost-validation'):
        key=tuple(r[k] for k in ['n','p','q','H']);group=groups[key].setdefault(r['algorithm'],[]);group.append(r)
    expected=[]
    for key,algs in groups.items():
        a,d=algs['modular_dfs'],algs['direct']
        if len(a)!=3 or len(d)!=3:raise ValueError('Cost repetitions')
        ma=statistics.median(r['total_seconds'] for r in a);md=statistics.median(r['total_seconds'] for r in d)
        if int(a[0]['examined'])<int(a[0]['candidate_total']) and ma>md:
            expected.append(dict(zip(['n','p','q','H'],key),reduction=1-int(a[0]['examined'])/int(a[0]['candidate_total']),modular_median_seconds=ma,direct_median_seconds=md,record_ids=[r['record_id'] for r in a+d]))
    if len(expected)!=2 or by['H409']['counterexamples']!=expected:raise ValueError('H409 performance evidence/Subject mismatch')
    if by['H411']['counterexamples'] or by['H409']['status']!='empirically_not_supported' or by['H411']['status']!='explained_by_known_structure':raise ValueError('H409/H411 semantic state')
    for ident,before,after in [('H409',[],expected),('H411',expected,[])]:
        history=by[ident]['history']
        if len(history)!=2 or history[-1]['event']!='evidence_correction' or history[-1]['before_counterexamples']!=before or history[-1]['after_counterexamples']!=after:raise ValueError('Correction history')
        if history[-1]['dataset_sha256']!=entries['cost-validation']['sha256']:raise ValueError('Correction source')
    # Check the mathematics that the other finite counterexamples purport to refute.
    count=lambda m,M:len({pow(x,m,M) for x in range(M)})
    if [count(3,7),count(5,7)]!=[3,7] or [count(11,617),count(13,617)]!=[57,617]:raise ValueError('H401')
    if {x*x%6 for x in range(6)}!={0,1,3,4}:raise ValueError('H402')
    if Counter(x*x%9 for x in range(9))[0]!=3 or Counter(x*x%9 for x in range(9))[1]!=2:raise ValueError('H403')
    if pow(2,1,4)==pow(2,3,4):raise ValueError('H404')
    if {pow(x,6,7) for x in range(7)}=={-pow(x,6,7)%7 for x in range(7)}:raise ValueError('H405')
    if count(2,8)==2*count(2,4)+count(2,2)-2*count(2,1):raise ValueError('H407')
    # Exclude unrelated performance-shaped evidence from every mathematical hypothesis.
    for ident,h in by.items():
        if ident!='H409' and any('modular_median_seconds' in c or 'direct_median_seconds' in c for c in h['counterexamples']):raise ValueError('Performance evidence attached to mathematics')
    return {'status':'PASS','hypotheses':len(by),'performance_examples':len(expected),'method':'data references, exact Subjects and independent median calculation; not ledger regeneration'}

if __name__=='__main__':print(json.dumps(check()))
