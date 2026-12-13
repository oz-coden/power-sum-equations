"""Standalone: exact point fibers, pair/excess/triples and two old examples."""
import collections,json
for M,z,p,q in [(37,26,3,3),(127,107,6,6)]:
 def positive(k):
  A={(0,0)}
  for _ in range(k):A={(u+x,v+y) for u,v in A for x,y in [(0,0),(1,0),(0,1),(-1,-1)]}
  return A
 D={(u-x,v-y) for u,v in positive(p) for x,y in positive(q)};C=collections.Counter((u+z*v)%M for u,v in D);h=collections.Counter(C.values());pairs=sum(t*(t-1)//2 for t in C.values());triples=sum(t*(t-1)*(t-2)//6 for t in C.values());V=len(D);I=len(C)
 assert max(C.values())<=3 and I==V-pairs+triples
 print(json.dumps({'M':M,'p':p,'q':q,'points':V,'image_count':I,'histogram':[M-I,*[h[j] for j in range(1,4)]],'pair_count':pairs,'excess':V-I,'triple_count':triples,'scope':'finite examples; ordinary proofs separate'}))
