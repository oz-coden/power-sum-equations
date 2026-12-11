"""R3 summary formulas and bitset reach; residue4's finite-ring caps are unchanged."""
import hashlib,json,math
from collections import Counter
from .residue4 import factors,kernel,phi_prime,periodic_contract,profile
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def family(M):
 primary={}
 for p,a in factors(M):
  cyclic=[phi_prime(p,a)] if p!=2 or a<=2 else [2,2**(a-2)]
  for order in cyclic:
   if order==1:continue
   for ell,b in factors(order):primary.setdefault(ell,[]).append(b)
 return [[p,sorted(v)] for p,v in sorted(primary.items())]
def block(M):return 'holdout' if hashlib.sha256(canonical(family(M))).digest()[0]%3==0 else 'discovery'
def metrics(m,M):
 if type(m) is not int or not 1<=m<=100 or type(M) is not int or not 2<=M<=1500:raise ValueError('R3 dedicated summary contract')
 hist=Counter({1:1});zero=1;unit=1;phi=1;symmetric=True;uniform=True;local=[]
 for p,a in factors(M):
  z=p**(a-(a+m-1)//m);part=Counter({z:1});K=kernel(m,p,a);unit*=phi_prime(p,a)//K;phi*=phi_prime(p,a);zero*=z
  for t in range((a-1)//m+1):
   b=a-m*t;f=kernel(m,p,b)*p**((m-1)*t);part[f]+=phi_prime(p,b)//kernel(m,p,b)
  combined=Counter()
  # Rebuild the CRT fiber histogram: multiplicities count output residues.
  if not local:combined=part
  else:
   for u,c in hist.items():
    for v,d in part.items():combined[u*v]+=c*d
  hist=combined;local.append([p,a,[[str(k),str(v)] for k,v in sorted(part.items())]])
  symmetric &= (m%2==1 or a==1) if p==2 else (phi_prime(p,a)//K)%2==0
  uniform &= len(part)==1
 A,lam=periodic_contract(M);count=sum(hist.values());assert sum(v*c for v,c in hist.items())==M
 return {'residue_count':str(count),'theory_count':str(count),'difference':'0','density_numerator':str(count),'density_denominator':str(M),'density_approx':count/M,'fiber_histogram':[[str(k),str(v)] for k,v in sorted(hist.items())],'fiber_min':str(min(hist)),'fiber_max':str(max(hist)),'zero_fiber':str(zero),'zero_share_approx':zero/M,'max_fiber_share_approx':max(hist)/M,'unit_image_count':str(unit),'nonunit_image_count':str(count-unit),'unit_input_count':str(phi),'nonunit_input_count':str(M-phi),'uniform_fibers':bool(uniform),'permutation':count==M,'negation_invariant':bool(symmetric),'eventual_start':A,'function_period':lam,'minimum_eventual_image_count':str(2**len(factors(M))),'period_minimum_attained':m>=A and count==2**len(factors(M)),'factorization':[[p,a] for p,a in factors(M)],'modulus_kind':'prime' if len(factors(M))==1 and factors(M)[0][1]==1 else 'prime_power' if len(factors(M))==1 else 'composite_mixed','group_family':family(M)}
def rotate(bits,r,M):
 mask=(1<<M)-1;r%=M
 return ((bits<<r)|(bits>>(M-r)))&mask if r else bits
def add(bits,R,M):
 full=(1<<M)-1
 if bits==full:return full
 out=0
 for r in R:
  out|=rotate(bits,r,M)
  if out==full:break
 return out
def members(bits,M):return [v for v in range(M) if bits>>v&1]
def signed_family(m,M,K):
 R=tuple(profile(m,M));negative=tuple((-v)%M for v in R);table={(0,0):1};full=(1<<M)-1
 for k in range(1,K+1):
  for p in range(k+1):
   q=k-p;table[p,q]=add(table[p-1,q],R,M) if p else add(table[p,q-1],negative,M)
 if not m:tau=None
 else:
  bits=1;tau=0
  while bits!=full:
   bits=add(bits,R,M);tau+=1
   if tau>M-1:raise ValueError('positive saturation bound')
 return R,table,tau
