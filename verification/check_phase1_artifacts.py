#!/usr/bin/env python3
"""Check saved experimental counts and actual solution sets by separate recursion."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys
import subprocess
import jsonschema
import yaml

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'verification'))
from certificate_checker import check,load_json


def require(test,message):
    if not test: raise RuntimeError(message)


def power(a,n):
    out=1
    for _ in range(n):out*=a
    return out


def oracle(n,p,q,c,values):
    found=set();singles={7:0,8:0,9:0};joint=0
    powers={a:power(a,n) for a in values}
    def visit(z,total):
        nonlocal joint
        if len(z)==p+q:
            flags=[(total-c)%m==0 for m in (7,8,9)]
            for m,yes in zip((7,8,9),flags):singles[m]+=int(yes)
            joint+=int(all(flags))
            if total==c:found.add((z[:p],z[p:]))
            return
        sign=1 if len(z)<p else -1
        for a in values:visit(z+(a,),total+sign*powers[a])
    visit((),0)
    return found,singles,joint


def attributes(n,p,q,c,solutions):
    result={'ordered':len(solutions),'side_orbits':len({(tuple(sorted(x)),tuple(sorted(y))) for x,y in solutions})}
    storage=set();primitive=nontrivial=reduced=indecomposable=combined=0
    for x,y in solutions:
        a,b=tuple(sorted(x)),tuple(sorted(y))
        storage.add(min((a,b),(b,a)) if p==q and c==0 else (a,b))
        primitive_here=bool(p+q) and math.gcd(*x,*y)==1
        nontrivial_here=not(c==0 and Counter(x)==Counter(y))
        reduced_here=not bool(set(x)&set(y))
        primitive+=primitive_here;nontrivial+=nontrivial_here;reduced+=reduced_here
        combined+=primitive_here and nontrivial_here and reduced_here
        terms=[power(v,n) for v in x]+[-power(v,n) for v in y]
        indecomposable+=not any(sum(terms[i] for i in selected)==0 for k in range(1,p+q) for selected in itertools.combinations(range(p+q),k))
    result.update(storage_orbits=len(storage),primitive=primitive,nontrivial=nontrivial,
                  cancellation_reduced=reduced,indecomposable=indecomposable,
                  primitive_nontrivial_reduced=combined,trivial=len(solutions)-nontrivial)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cff-schema',type=Path)
    args=parser.parse_args()
    schema=json.loads((ROOT/'verification/condition-certificate.schema.json').read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    validator=jsonschema.Draft202012Validator(schema)
    count=0
    for path in sorted((ROOT/'datasets/phase-1/certificates').glob('*.json')):
        record=load_json(path);label=path.stem
        if label=='sixth-structure':
            req={'equation':{'n':6,'p':5,'q':1,'c':'0'},'domain':'positive','primitive':True}
        else:
            sixth=label.startswith('sixth-mod')
            m=int(label.removeprefix('sixth-mod')) if sixth else 9
            require(label in ['sixth-mod7','sixth-mod8','sixth-mod9','sixth-mod504','three-cubes-mod9'],'Unknown certificate artifact')
            req={'equation':{'n':6 if sixth else 3,'p':5 if sixth else 3,'q':1 if sixth else 0,'c':'0' if sixth else '4'},
                 'domain':'positive','primitive':sixth,'modulus':m,'bounds':None}
        require(record['request']==req,'Artifact request changed')
        validator.validate(record['certificate'])
        require(check(record['certificate'],req)==record['verification'],'Certificate verdict differs')
        count+=1
    require(count==6,'Expected six independently replayed artifacts')
    report=json.loads((ROOT/'datasets/phase-1/comparison.json').read_text())
    require(re.fullmatch(r'[0-9a-f]{40}',report['implementation_commit']) is not None,'Missing experiment revision')
    for path,digest in report['source_sha256'].items():
        target=(ROOT/path).resolve()
        require(target.is_relative_to(ROOT),'Input hash path escapes repository')
        historical=subprocess.check_output(['git','show',report['implementation_commit']+':'+path],cwd=ROOT)
        require(hashlib.sha256(historical).hexdigest()==digest,'Historical experiment source differs: '+path)
    identifiers=set();candidates=0
    for row in report['rows']:
        require(row['experiment_id'] not in identifiers,'Duplicate experiment ID');identifiers.add(row['experiment_id'])
        n,p,q,c,H=(int(row[k]) for k in ('n','p','q','c','height'))
        require(row['domain'] in ['positive','integer'] and H in [2,4,8] and p+q<=6,'Unexpected experiment box')
        values=range(1,H+1) if row['domain']=='positive' else range(-H,H+1)
        solutions,singles,joint=oracle(n,p,q,c,values)
        saved={(tuple(map(int,x)),tuple(map(int,y))) for x,y in row['solutions']}
        require(len(saved)==len(row['solutions']) and saved==solutions,'Actual solution sets differ')
        expected=attributes(n,p,q,c,solutions)
        require({k:int(v) for k,v in row['counts'].items()}==expected,'Classification counts differ')
        require(row['single_modulus_passes']=={str(m):str(v) for m,v in singles.items()},'Single-filter counts differ')
        require(int(row['joint_passes'])==joint,'Joint-filter count differs')
        total=len(values)**(p+q);require(int(row['ordered_candidates'])==total,'Candidate total differs');candidates+=total
    require(len(identifiers)==48,'Expected 48 complete small boxes')
    cff=yaml.safe_load((ROOT/'CITATION.cff').read_text())
    require(cff['authors']==[{'family-names':'oz-coden','website':'https://github.com/oz-coden'}],'Public author metadata changed')
    require(cff['license']==['MIT','CC-BY-4.0'] and not any(k in cff for k in ['doi','identifiers']),'License or identifier metadata')
    cff_status='project fields checked; official schema not supplied'
    if args.cff_schema:
        raw=args.cff_schema.read_bytes()
        require(hashlib.sha256(raw).hexdigest()=='0b8d22140da702d766df318dcff3a91af2f39521298dcf36d76315fd99cc169b','Unpinned CFF schema')
        jsonschema.validate(cff,json.loads(raw));cff_status='official CFF 1.2.0 schema PASS'
    print(json.dumps({'status':'PASS','certificates':count,'complete_box_oracles':len(identifiers),
                      'ordered_candidates':candidates,'cff':cff_status,'experiment_source_hashes':len(report['source_sha256'])}))


if __name__=='__main__':main()
