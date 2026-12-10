"""Bounded follow-up of the initially locally unexcluded Phase 4 boundary cells."""
import argparse,gzip,hashlib,json,subprocess,time
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]


def build(output):
    from powersum.v2 import Equation,Subject
    from powersum.search import solve
    from .search_checker import check
    start=time.perf_counter();results=[]
    for p,q,c in [(1,2,3),(1,3,-5),(1,3,4),(2,2,4)]:
        s=Subject(Equation(3,p,q,c),20);r=solve(s,'mitm_hash');check(r,s.to_dict(),r['bounds']);results.append(r)
        if time.perf_counter()-start>60:raise TimeoutError('Followup60s cap')
    record={'schema_version':'4-followup','implementation_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'source_hashes':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['verification/boundary_followup4.py','powersum/search.py','powersum/v2.py','powersum/model.py','verification/search_checker.py','verification/subject_contract.py']},
        'primary_manifest_hash':hashlib.sha256((ROOT/'datasets/phase-4/manifest.json').read_bytes()).hexdigest(),'height':20,'candidate_cap_total':600000,'seconds_cap':60,'results':results,'wall_seconds':time.perf_counter()-start,'guarantee':'complete finite boxes plus checked witnesses; no global absence from negative results'}
    output.write_bytes(gzip.compress((json.dumps(record,sort_keys=True)+'\n').encode(),mtime=0));return record


def inspect(record):
    # No optimized code imported along this verification path.
    from .search_checker import check
    for p,h in record['source_hashes'].items():
        current=(ROOT/p).read_bytes();historical=subprocess.check_output(['git','show',record['implementation_sha']+':'+p],cwd=ROOT)
        if hashlib.sha256(current).hexdigest()!=h or current!=historical:raise ValueError('Followup source revision')
    if hashlib.sha256((ROOT/'datasets/phase-4/manifest.json').read_bytes()).hexdigest()!=record['primary_manifest_hash']:raise ValueError('Followup parent-data hash')
    total=0
    for r in record['results']:check(r,r['subject'],r['bounds']);total+=int(r['candidate_total'])
    if len(record['results'])!=4 or total>600000 or any(not r['complete'] for r in record['results']):raise ValueError('Followup scope/completion')
    return {'status':'PASS','boxes':4,'candidates':total,'solution_counts':[r['guarantee']['lower'] for r in record['results']]}


def refine(record):
    root=ROOT/'datasets/phase-4';m=json.loads((root/'manifest.json').read_text());e=next(e for e in m['datasets'] if e['id']=='finite-boundaries');initial=[json.loads(s) for s in gzip.decompress((root/e['path']).read_bytes()).splitlines()];out=[]
    for r in initial:
        if r['global_existence']!='unknown':continue
        n,p,q,c=r['n'],r['p'],r['q'],int(r['c']);status='unknown';reason='not settled by current follow-up';w=None;proof=[]
        if p==0 and c>0 or q==0 and c<0:status='no';reason='one-sided sign';proof=['T215']
        elif p==q==1 and n==3 and abs(c)==2:status='no';reason='small monomial difference gap';proof=['T411']
        elif (n,p,q,c) in [(3,1,2,2),(3,2,1,-2)]:status='yes';reason='height7 identity, side exchange';proof=['T204'];w=[['7'],['5','6']] if c==2 else [['5','6'],['7']]
        else:
            for a in record['results']:
                d=a['subject']['equation']
                if (d['n'],d['p'],d['q'],int(d['c']))==(n,p,q,c) and a['solutions']:w=a['solutions'][0]
                elif (d['n'],d['q'],d['p'],-int(d['c']))==(n,p,q,c) and a['solutions']:w=list(reversed(a['solutions'][0]))
            if w is not None:status='yes';reason='height20 witness, with side exchange if required';proof=['T204','T218']
        if w:
            x,y=[[int(v) for v in side] for side in w]
            if len(x)!=p or len(y)!=q or sum(a**n for a in x)-sum(a**n for a in y)!=c:raise ValueError('Refinement witness')
        out.append({'record_id':r['record_id'],'initial_status':'unknown','n':n,'p':p,'q':q,'c':str(c),'updated_global_existence':status,'reason':reason,'witness':w,'proof_ids':proof,'source_dataset_sha256':e['sha256']})
    return {'schema_version':'4-followup','primary_boundary_sha256':e['sha256'],'initial_unknown':len(out),'updated_statuses':dict(Counter(r['updated_global_existence'] for r in out)),'cells':out,'absence_scope':'Only sign or T411 proves global absence; height20 misses remain unknown'}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--generate',action='store_true');a=ap.parse_args();p=ROOT/'verification/evidence/phase4/boundary-followup.json.gz'
    record=build(p) if a.generate else json.loads(gzip.decompress(p.read_bytes()));result=inspect(record);refined=refine(record);target=ROOT/'datasets/phase-4/boundary-refinement.json'
    if a.generate:target.write_text(json.dumps(refined,ensure_ascii=False,indent=2)+'\n')
    elif json.loads(target.read_text())!=refined:raise ValueError('Refinement mismatch')
    print(json.dumps({**result,'refined_statuses':refined['updated_statuses']}))
