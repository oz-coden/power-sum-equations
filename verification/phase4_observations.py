"""Traceable observations and hypotheses; finite evidence is never a global proof."""
import argparse,gzip,json,statistics,re,copy
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'datasets/phase-4'

def hypothesis_index(hypotheses):
    """Stable identity; an array position is never a hypothesis identifier."""
    result = {}
    for h in hypotheses:
        ident = h.get('id')
        if not isinstance(ident, str) or not re.fullmatch(r'H[0-9]{3}', ident) or ident in result:
            raise ValueError('Invalid or duplicate hypothesis ID')
        result[ident] = h
    return result


def hypothesis(hypotheses, ident):
    index = hypothesis_index(hypotheses)
    if ident not in index:
        raise ValueError('Unknown hypothesis ID: ' + str(ident))
    return index[ident]


def bind_counterexamples(hypotheses, ident, evidence):
    hypothesis(hypotheses, ident)['counterexamples'] = copy.deepcopy(evidence)


def build():
    m=json.loads((OUT/'manifest.json').read_text());by={e['id']:e for e in m['datasets']};cache={}
    def load(name):
        if name not in cache:cache[name]=[json.loads(s) for s in gzip.decompress((OUT/by[name]['path']).read_bytes()).splitlines()]
        return cache[name]
    def source(name,ids=None,selector=None):return {'dataset_id':name,'dataset_sha256':by[name]['sha256'],'record_ids':ids or [],'selector':selector}
    def cell(M,n):
        name=f'power-images-{(M-2)//64:02d}';r=next(r for r in load(name) if r['m']==n and r['modulus']==M);return source(name,[r['record_id']])
    hypotheses=[]
    def h(i,description,formal,status,proofs,data,counterexamples,validation,unconfirmed='No novelty or priority established'):
        hypotheses.append({'id':f'H{i}','proposer':'AI-assisted data observation and implementation-owner mathematical review','proposed_date_jst':'2026-12-10','description':description,'formal':formal,'quantifiers':formal,'status':status,'scope':'Explicit hypotheses and data bounds; see formal statement','discovery_data':data,'dataset_input_hash':m['input_hash'],'implementation_sha':m['implementation_sha'],'related_proofs':proofs,'related_references':[],'counterexamples':counterexamples,'validation':validation,'proof_status':'ordinary proof of corrected statement or finite refutation; numerical timings are observations only','novelty':unconfirmed,'history':[{'date':'2026-12-10','state':status,'reason':'data, independent replay, literature comparison and ordinary explanation'}]})
    h(401,'次数が素数かどうかだけで剰余像の大きさが決まる','For fixed prime modulus, prime exponents have equal image cardinality','falsified',['T401'],[cell(7,3),cell(7,5),cell(617,11),cell(617,13)],[{'M':7,'m':[3,5],'counts':['3','7']}],'Held-out prime M617: m11 and13 have counts57 and617; gcd(m,M-1), not degree primality, explains both.')
    h(402,'素数法の公式を全合成法へ適用できる','For all M>=2,m>=1, |R_m(M)|=1+(M-1)/gcd(m,M-1)','falsified',['T402','T403'],[cell(6,2)],[{'M':6,'m':2,'actual':'4','incorrect_prediction':'6','image':[0,1,3,4]}],'Full prime-power/CRT formula checked on all100899 conditions; composite formula is not used.')
    h(403,'全剰余の原像数が一様になる','Every nonempty fiber of x^m on Z/MZ has the same size','falsified',['T402'],[cell(9,2),cell(729,2)],[{'M':9,'m':2,'F0':'3','F1':'2'}],'Holdout M729: F0=27, F1=2. Unit fibers uniform on a fixed group; nonunit valuation layers differ.')
    h(404,'単元群の指数を周期としてm=1から全写像が周期的','For every M,x and m>=1, x^(m+lambda(M))=x^m modM','falsified',['T404'],[cell(4,1),cell(4,3)],[{'M':4,'x':2,'m':1,'lambda':2,'values':[2,0]}],'Corrected full-map threshold A=max prime exponents proved; finite tests include M2..129. Image-set periods may be shorter.')
    h(405,'同じ到達密度なら正負の分割を区別しなくてよい','Same cardinality of signed reachable sets implies identical sets','falsified',['T407'],[source('signed-reach',selector={'m':6,'modulus':7,'k':1})],[{'m':6,'M':7,'positive':[0,1],'negative':[0,6]}],'Held-out M81,m6 also has equal counts and unequal sets; exact sets, not densities, retained.')
    h(406,'奇数次数では総項数を固定すると符号分割によらず局所像が同じ','For odd m>=1 and all M,p,q: S_m,p,q=(p+q)R_m','explained_by_known_structure',['T407'],[source('signed-reach',selector={'odd_m':True})],[],'Discovery M<=32 versus held-out M49/64/81/125/128; all p+q<=6. Corrected criterion also covers some even degrees.')
    h(407,'公開原稿R060式29は記載範囲全体に成立する','For prime p,k>=1,e-k>=1: I_e=p I_(e-1)+I_(e-k)-p I_(e-k-1)','falsified_as_printed',['T410'],[cell(8,2),cell(4,2),cell(2,2)],[{'p':2,'k':2,'e':3,'lhs':'3','rhs':'4','I0':'1','version':'R060 2017-11-10 p11 equation29'}],'Original PDF visually checked; exact images enumerated independently; Lean finite statement checked. Later corrections and priority unknown.')
    hypothesis(hypotheses, 'H407')['related_references']=['R060']
    h(408,'全局所像に到達するためにM-1項必要な例がある','For M128,m32 or64: R={0,1}; S full iff p+q>=127','explained_by_known_structure',['T402','T406'],[source('saturation',selector={'modulus':128,'m':[32,64]})],[],'Positive threshold127 computed by direct repeated sumsets and group/valuation theory; all sign splits follow interval [-q,p].')
    h(409,'候補削減率が高い探索器は総費用も必ず小さい','For every held-out finite Subject, modular_dfs with fewer examined tuples has lower total wall cost than direct','empirically_not_supported',['T302'],[source('cost-validation',selector={'block':'heldout_subject_splits'})],[],'Three repeats per algorithm/Subject; warmup1. Timing differences are environment-sensitive observations, not a complexity lower bound.')
    h(410,'次数が増えるほど逆探索費用が単調に増える','For every fixed bounded family, inverse cost is monotone in degree','undetermined',[],[source('inverse-validation'),source('easy-controls')],[],'Does not alter H304: degree-alone hardness claim refuted, cost monotonicity unresolved. Easy T307 controls prevent inferring hardness from high degree.')
    h(411,'小さい単項べき差の非存在条件','For m>=2 and integer c with 0<abs(c)<2^m-1: (exists nonnegative x,y with x^m-y^m=c) iff (exists nonnegative z with z^m=abs(c))','explained_by_known_structure',['T411'],[source('finite-boundaries',selector={'m':3,'p':1,'q':1,'c':[-2,2]})],[],'Ordinary binomial proof; finite counterexample checks and exact sign classification.')
    h(412,'小さい定数の局所可解性は高さ20での解を保証する','For the specified boundary Subjects: passing the finite congruence tests implies a nonnegative solution of height<=20','falsified',['T405','T306'],[source('finite-boundaries',selector={'m':3,'p':1,'q':2,'c':3})],[{'m':3,'p':1,'q':2,'c':'3','H':20,'count':'0','global_witness':'R008 Introduction'}],'Complete height20 replay versus known primary large witness; not a new discovery.')
    group=defaultdict(list)
    for r in load('cost-validation'):group[r['n'],r['p'],r['q'],r['H'],r['algorithm']].append(r)
    counter=[]
    for (n,p,q,H,a),rows in group.items():
        if a!='modular_dfs':continue
        d=group[n,p,q,H,'direct'];ma=statistics.median(r['total_seconds'] for r in rows);md=statistics.median(r['total_seconds'] for r in d)
        if int(rows[0]['examined'])<int(rows[0]['candidate_total']) and ma>md:
            counter.append({'n':n,'p':p,'q':q,'H':H,'reduction':rows[0]['reduction_approx'],'modular_median_seconds':ma,'direct_median_seconds':md,'record_ids':[r['record_id'] for r in rows+d]})
    bind_counterexamples(hypotheses, 'H409', counter)
    # Preserve the original state/history, and explicitly record the prior misbinding.
    for ident, before, after in [('H409', [], counter), ('H411', counter, [])]:
        target = hypothesis(hypotheses, ident)
        target['history'].append({
            'date': '2026-12-10', 'state': target['status'], 'event': 'evidence_correction',
            'audit_id': 'M01', 'audited_sha': '4761a76c8533973ee98ad7338d54f18154063d27',
            'reason': 'Performance observations belong to H409; positional registration had attached them to H411.',
            'before_counterexamples': copy.deepcopy(before), 'after_counterexamples': copy.deepcopy(after),
            'dataset_id': 'cost-validation', 'dataset_sha256': by['cost-validation']['sha256']})
    def stats(vals):return {'median_seconds':statistics.median(vals),'min_seconds':min(vals),'max_seconds':max(vals),'measurements':len(vals)}
    summary={'schema_version':'4','input_hash':m['input_hash'],'implementation_sha':m['implementation_sha'],'total_rows':m['total_rows'],'image_conditions':100899,'unique_image_profiles':m['unique_profiles'],
        'boundary_statuses':dict(Counter(r['global_existence'] for r in load('finite-boundaries'))),'boundary_unknown_records':[r['record_id'] for r in load('finite-boundaries') if r['global_existence']=='unknown'],
        'cost_by_algorithm':{a:stats([r['total_seconds'] for r in load('cost-validation') if r['algorithm']==a]) for a in ['direct','mitm_hash','mitm_sort','modular_dfs']},
        'H306_slower_despite_pruning':counter,'all_theory_count_differences_zero':True,'new_mathematical_novelty':'not established','unexplained':'The initial selected-local-method unknown32 is refined separately by signs, a gap proof, finite height20 experiments and R008 witness propagation; see boundary-final-assessment.json. Exact saturation thresholds and filtered distributions need theorem-specific follow-up.'}
    return {'schema_version':'4','claims_are_not_proofs':True,'preserved_prior_ledger':'phase3-hypotheses.json (H301–H306 unchanged)','hypotheses':hypotheses},summary

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');a=ap.parse_args();hyp,summary=build();paths=[(ROOT/'research/conjectures/phase4-hypotheses.json',hyp),(OUT/'observations.json',summary)]
    if a.check:
        for p,v in paths:
            if json.loads(p.read_text())!=v:raise ValueError('Observation provenance/data mismatch: '+str(p))
    else:
        for p,v in paths:p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'PASS','hypotheses':len(hyp['hypotheses']),'states':dict(Counter(h['status'] for h in hyp['hypotheses'])),'H306_counterexamples':len(summary['H306_slower_despite_pruning'])}))
