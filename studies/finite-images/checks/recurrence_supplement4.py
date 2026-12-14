"""Bounded finite checks for the new ordinary-proof candidate T412.

Successive modular multiplication is independent of the unit-kernel formula.
The 173-condition audit grid is reproduced exactly; a larger finite grid and
Seraj's cardinality formula are cross-checked without changing the main census.
"""
import argparse,gzip,hashlib,json,math,time,subprocess
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SPEC={'primes':[2,3,5,7,11,13,17,19,23,29,31],'maximum_k':24,'maximum_e':16,'maximum_modulus':65536,'audit_primes':[2,3,5,7,11,13],'audit_maximum_k':16,'audit_exponents':list(range(15)),'scope':'finite residue images only; not unknown integer solution search or a proof of the general recurrence'}
def valuation(k,p):
    s=0
    while k%p==0:k//=p;s+=1
    return s

def seraj_count(p,k,e):
    # R061 Theorem 1.1 / R062 Theorem 1, only in the stated k>=2,e>=1 range.
    alpha=(p-1)//math.gcd(k,p-1);beta=valuation(k,p) if p%2 else valuation(k,2)+1 if k%2==0 else 0;gamma=e%k or k
    term=Fraction(p**k,p**(beta+1))*Fraction(p**e-p**gamma,p**k-1);tail=Fraction(p**gamma,p**(beta+1))
    value=alpha*(term+math.ceil(tail))+1
    if value.denominator!=1:raise ValueError('Nonintegral closed-form result')
    return int(value)

def compute():
    start=time.perf_counter();records=[];audit=[];extra=[];formula=0;checks=0
    for p in SPEC['primes']:
        if any(p%d==0 for d in range(2,math.isqrt(p)+1)):raise ValueError('Prime grid')
        images={};units={}
        for e in range(SPEC['maximum_e']+1):
            N=p**e
            if N>SPEC['maximum_modulus']:break
            allsets=[set() for _ in range(SPEC['maximum_k']+1)];unitsets=[set() for _ in range(SPEC['maximum_k']+1)]
            for x in range(N):
                value=1;unit=math.gcd(x,N)==1
                for k in range(1,SPEC['maximum_k']+1):
                    value=value*x%N;allsets[k].add(value)
                    if unit:unitsets[k].add(value)
            for k in range(1,SPEC['maximum_k']+1):
                images[k,e]=len(allsets[k]);units[k,e]=len(unitsets[k]) if e else None
                records.append({'p':p,'k':k,'e':e,'modulus':N,'image_count':str(images[k,e]),'unit_image_count':None if e==0 else str(units[k,e])})
                if k>=2 and e>=1:
                    if seraj_count(p,k,e)!=images[k,e]:raise ValueError('Seraj cardinality formula finite discrepancy')
                    formula+=1
            if time.perf_counter()-start>90:raise TimeoutError('Finite supplement cap')
        for (k,e),I in images.items():
            if e<k+1:continue
            delta=I-p*images[k,e-1]-images[k,e-k]+p*images[k,e-k-1];unit_delta=units[k,e]-p*units[k,e-1]
            if delta!=unit_delta:raise ValueError('Ordinary proof reduction discrepancy')
            expected=-1 if (p,k,e)==(2,2,3) else 0
            if delta!=expected:raise ValueError('Candidate T412 finite discrepancy')
            row={'p':p,'k':k,'e':e,'delta':str(delta),'lhs':str(I),'rhs':str(I-delta)};extra.append(row);checks+=1
            if p in SPEC['audit_primes'] and k<=SPEC['audit_maximum_k'] and e in SPEC['audit_exponents']:audit.append(row)
    if len(audit)!=173 or [r for r in audit if r['delta']!='0']!=[{'p':2,'k':2,'e':3,'delta':'-1','lhs':'3','rhs':'4'}]:raise ValueError('Audit grid replay')
    deterministic={'schema_version':'4-recurrence-candidate','proposition_id':'T412','status':'ordinary_proof_candidate_pending_independent_review','specification':SPEC,'records':records,'audit_recurrence_conditions':audit,'expanded_recurrence_conditions':extra,'closed_formula_comparisons':formula,'exception_count':sum(r['delta']!='0' for r in extra),'novelty':'not established; no priority claim'}
    return deterministic,{'wall_seconds':time.perf_counter()-start,'image_conditions':len(records),'audit_conditions':len(audit),'expanded_conditions':len(extra),'formula_comparisons':formula}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path);ap.add_argument('--check',action='store_true');a=ap.parse_args();data,metrics=compute()
    source_names=['verification/recurrence_supplement4.py','research/theory/phase4-recurrence-supplement.md']
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in source_names}
    encoded=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
    if a.check:
        saved=json.loads(gzip.decompress((ROOT/'verification/evidence/phase4/recurrence-supplement.json.gz').read_bytes()))
        if {k:v for k,v in saved.items() if k not in ['implementation_sha','source_hashes','input_hash']}!=data:raise ValueError('Stored finite mathematics differs')
        sources=saved['source_hashes']
        if saved['input_hash']!=hashlib.sha256(encoded({'specification':SPEC,'sources':sources})).hexdigest():raise ValueError('Supplement input provenance')
        for p,h in sources.items():
            if hashlib.sha256(subprocess.check_output(['git','show',saved['implementation_sha']+':'+p],cwd=ROOT)).hexdigest()!=h:raise ValueError('Supplement producing revision')
    if a.output:
        data.update(implementation_sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),source_hashes=hashes,input_hash=hashlib.sha256(encoded({'specification':SPEC,'sources':hashes})).hexdigest())
        a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_bytes(gzip.compress((json.dumps(data,sort_keys=True,separators=(',',':'))+'\n').encode(),mtime=0))
    print(json.dumps({'status':'PASS',**metrics,'candidate':'T412','scope':'finite checks supplement the ordinary proof; no formalization or novelty claim'}))
