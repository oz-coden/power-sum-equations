#!/usr/bin/env python3
"""Replay v2 local evidence with dense state and independent coordinate options."""
import json,math
from .subject_contract import parse_subject,require,power


def check(cert,expected_request):
    require(type(cert) is dict and set(cert)=={'schema_version','kind','request','evidence','condition','generation'},'Certificate fields')
    require(cert['schema_version']=='2' and cert['kind']=='residue-gcd-nonzero','Certificate semantics')
    require(json.dumps(cert['request'],sort_keys=True)==json.dumps(expected_request,sort_keys=True),'External context mismatch')
    r=expected_request
    require(type(r) is dict and set(r)=={'schema_version','subject','modulus'} and r['schema_version']=='2','Request fields')
    n,p,q,c,H=parse_subject(r['subject']);s=r['subject'];m=r['modulus']
    require(type(m) is int and 2<=m<=512,'Modulus')
    require(type(cert['generation']) is dict and set(cert['generation'])=={'method','implementation'} and all(type(v) is str and v for v in cert['generation'].values()),'Descriptive provenance')
    # Solve the interval-residue existence test separately for zero and nonzero values.
    opts=[]
    lo=1 if s['domain']=='positive' else 0 if s['domain']=='nonnegative' else (None if H is None else -H)
    for residue in range(m):
        if s['domain']!='positive' and residue==0 and (H is None or lo<=0<=H):opts.append([0,0])
        if H is None:has_nonzero=True
        else:
            first=lo+(residue-lo)%m
            has_nonzero=first<=H and (first!=0 or first+m<=H)
        if has_nonzero:opts.append([residue,1])
    opts.sort();stride=(m+1)*2
    state=bytearray(m*stride);state[2*m]=1
    layers=[[[0,m,0]]];images=[];work=0
    for i in range(p+q):
        image=sorted(set((((1 if i<p else -1)*power(a,n))%m,math.gcd(a,m),flag) for a,flag in opts))
        active=[(index//stride,(index%stride)//2,index%2) for index,b in enumerate(state) if b]
        work+=len(image)*len(active);require(work<=3_000_000,'Transition cap')
        new=bytearray(m*stride)
        for term,h,z in image:
            for v,g,b in active:new[((v+term)%m)*stride+2*math.gcd(g,h)+(b|z)]=1
        state=new
        images.append([list(v) for v in image]);layers.append([[i//stride,(i%stride)//2,i%2] for i,b in enumerate(state) if b])
    ev={'coordinate_options':opts,'images':images,'layers':layers}
    require(json.dumps(cert['evidence'],sort_keys=True)==json.dumps(ev,sort_keys=True),'Incomplete or false local evidence')
    admissible=[]
    for a in range(m):
        if any(state[a*stride+2*g+b] for g in range(m+1) for b in range(2) if (not s['filters']['primitive'] or g==1) and (not s['filters']['nonzero'] or b==1)):admissible.append(a)
    expected={'admissible_targets':admissible,'target_feasible':c%m in admissible}
    require(json.dumps(cert['condition'],sort_keys=True)==json.dumps(expected,sort_keys=True),'False condition')
    return {'valid':True,'guarantee':'necessary_condition' if expected['target_feasible'] else 'local_obstruction',
            'global_existence_established':False,'finite_search_coverage_established':False,
            'provenance_authenticated':False}


if __name__=='__main__':
    import argparse
    from pathlib import Path
    from .certificate_checker import load_json
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('request',type=Path);p.add_argument('certificate',type=Path);a=p.parse_args()
    print(json.dumps(check(load_json(a.certificate),load_json(a.request))))
