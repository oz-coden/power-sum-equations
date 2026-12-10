#!/usr/bin/env python3
"""Deterministic holdout/counterexample checks, no generator implementation used."""
import json,itertools
from pathlib import Path
from verification.subject_contract import power


def check():
    for H in [5,7]:
        counts={}
        for a,b in itertools.product(range(H+1),repeat=2):
            c=power(a,2)-power(b,2);counts[c]=counts.get(c,0)+1
            assert c%4!=2
        assert counts[0]==H+1
    actual={a*a-b*b for a,b in itertools.product(range(2),repeat=2)}
    assert 3 not in actual
    for m in [4,8]:assert any((a*a-b*b-3)%m==0 for a,b in itertools.product(range(m),repeat=2))
    for n,p,q in [(2,1,1),(3,2,1),(4,2,0),(6,2,2)]:
        images=[]
        for H in [4,5,7]:
            vals=set()
            for z in itertools.product(range(H+1),repeat=p+q):
                c=sum(power(a,n)*(1 if i<p else -1) for i,a in enumerate(z))
                if -20<=c<=20:vals.add(c)
            images.append(vals)
        assert images[0]<=images[1]<=images[2]
    return {'status':'PASS','holdout_heights':[5,7],'discovery_heights':[1,2,4,6],
            'independence_notice':'different height blocks remain mathematically related; no statistical independence claimed',
            'counterexamples':['H302 finite bounds','H303 diagonal rays'],'scope':'finite tests plus recorded ordinary explanations'}

if __name__=='__main__':print(json.dumps(check()))
