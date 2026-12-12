"""Standalone exact order-three examples; only Python standard library required."""
import json
for P in [37,127]:
 m=(P-1)//3;R={pow(x,m,P) for x in range(P)};A=[{0}]
 while len(A[-1])<P:A.append({(x+y)%P for x in A[-1] for y in R})
 T=len(A)-1
 def S(p,q):return {(x-y)%P for x in A[p] for y in A[q]}
 f=[next(q for q in range(T+1) if len(S(p,q))==P) for p in range(T+1)]
 predicted=[max(0,T-2*p,(T-p+1)//2) for p in range(T+1)];assert f==predicted
 E=min(p+q for p,q in enumerate(f));assert E==(2*T+2)//3
 print(json.dumps({'P':P,'m':m,'R':sorted(R),'T':T,'E':E,'U':max(p+q for p,q in enumerate(f)),'frontier':f,'scope':'finite exact examples; general and unbounded claims use the ordinary proof'}))
