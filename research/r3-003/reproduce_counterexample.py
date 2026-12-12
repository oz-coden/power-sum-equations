"""Standalone exact finite proof of the (m,M)=(12,37) H08 counterexample."""
import json
M=37
R={pow(x,12,M) for x in range(M)}
assert R=={0,1,10,26}
pure=[{0}]
for _ in range(6):pure.append({(x+y)%M for x in pure[-1] for y in R})
def signed(p,q):return {(x-y)%M for x in pure[p] for y in pure[q]}
front=[next(q for q in range(7) if len(signed(p,q))==M) for p in range(7)]
assert front==[6,4,2,2,1,1,0]
table=[[len(signed(p,k-p)) for p in range(k+1)] for k in range(7)]
assert table==[[1],[4,4],[10,13,10],[19,25,25,19],[28,34,37,34,28],[34,37,37,37,37,34],[37]*7]
assert min(p+q for p,q in enumerate(front))==4
print(json.dumps({'image':sorted(R),'frontier':front,'counts':table,'tau_plus':6,'tau_exists':4,'tau_all':6,'gap':2,'missing_pure_five':sorted(set(range(M))-pure[5]),'scope':'specific finite local counterexample, not global minimality or integer solvability'}))
