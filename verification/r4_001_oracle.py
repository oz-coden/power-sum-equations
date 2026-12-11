#!/usr/bin/env python3
"""Standalone unrestricted [0,H]^4 oracle; no project imports or pruning.

Split a^3-b^3-c^3-d^3=4 as (a^3-b^3)=(c^3+d^3)+4.
All colliding partial tuples are retained. Cubes use repeated multiplication.
"""
from collections import defaultdict
import time


def enumerate_box(height):
    if type(height) is not int or not 0 <= height <= 34:
        raise ValueError('Oracle contract: exact integer 0<=H<=34')
    started=time.perf_counter();index=defaultdict(list);values=range(height+1)
    cubes={a:a*a*a for a in values};left=right=matches=0;found=[]
    for a in values:
        for b in values:
            index[cubes[a]-cubes[b]].append((a,b));left+=1
    for c in values:
        for d in values:
            right+=1
            for a,b in index.get(cubes[c]+cubes[d]+4,()):
                if cubes[a]-cubes[b]-cubes[c]-cubes[d]!=4:raise ValueError('join arithmetic')
                found.append((a,b,c,d));matches+=1
            if time.perf_counter()-started>10:raise ValueError('oracle time cap; no complete verdict')
    if len(found)!=len(set(found)):raise ValueError('duplicate oracle solution')
    generated=left+right+right+matches
    if generated>10000:raise ValueError('oracle work cap')
    return {'height':height,'logical_box_tuples':str((height+1)**4),'left_partial_tuples':left,
            'right_partial_tuples':right,'lookups':right,'matched_tuples':matches,
            'generated_items':generated,'ordered_solutions':sorted(found),
            'complete':True,'stop_reason':'complete',
            'arithmetic':'Python integers; x*x*x; no congruence/order reduction'}


if __name__=='__main__':
    import json
    print(json.dumps({'boxes':[enumerate_box(h) for h in (33,34)],
        'scope':'exact finite boxes; no claim that the global solution set is finite'},indent=2))
