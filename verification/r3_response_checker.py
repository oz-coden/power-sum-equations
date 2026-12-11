"""Independent Python oracle for corrected UI contracts. No producer imports."""
import hashlib,json,math,subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path
from verification.r3_001_checker import factor,unit_group,group_block,plus,positive_tau
ROOT=Path(__file__).resolve().parents[1]
AUDITED='10bbcd933c3727a399db7c33afb7e8b8b237914e'
def need(ok,message):
 if not ok:raise ValueError(message)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
@lru_cache(None)
def signed(m,M):
 R={pow(x,m,M) for x in range(M)};P=[{0}]
 for k in range(10):P.append(plus(P[-1],R,M))
 table={(p,k-p):plus(P[p],{(-x)%M for x in P[k-p]},M) for k in range(11) for p in range(k+1)}
 return P,table
@lru_cache(None)
def exact(m,M):return Counter(pow(x,m,M) for x in range(M))
@lru_cache(None)
def schema():
 d=json.loads((ROOT/'research/r3-001/data-dictionary.json').read_text());return {t:{k:v['json_types'] for k,v in d[e].items()} for t,e in [('power','power-wide-00'),('signed','signed-wide'),('saturation','saturation-wide')]}
def typed(r,t):
 s=schema()[t];need(set(r)==set(s),'required fields')
 for k,types in s.items():
  v=r[k];kind='null' if v is None else 'boolean' if type(v) is bool else 'integer' if type(v) is int else 'approximate_float' if type(v) is float else 'array' if type(v) is list else 'string' if type(v) is str else 'invalid';need(kind in types or kind=='integer' and 'approximate_float' in types,'field type '+k)
def verify(m,tables,pool):
 plan=json.loads((ROOT/'experiments/r3_001-spec.json').read_text());need(m['specification']['plan']==plan and m['specification']['mode']=='allocated48040','frozen allocated plan');ids={f'power-wide-{i:02d}' for i in range(8)}|{'signed-wide','saturation-wide'};need(len(m['datasets'])==10 and {e['id'] for e in m['datasets']}==ids and set(tables)==ids,'complete dataset set');need(m['total_rows']==48040 and m['completed_power_conditions']==40000 and m['unexecuted_power_moduli']==[1401,1500],'scope');need(m['implementation_sha']=='a7fde6b26f062eee208cb0e0a148f018060fe48e','source');need(m['input_hash']==hashlib.sha256(canonical({'specification':m['specification'],'sources':m['source_hashes']})).hexdigest(),'input hash')
 expected_pool={f'R3I-{M}-{n}' for M in [1001,1024,1089,1225,1369] for n in [1,2,3,4,5,6,8,12,24,60,100]};need(len(pool)==55 and {r['record_id'] for r in pool}==expected_pool,'complete unique pool');profiles={r['record_id']:r for r in pool}
 for r in pool:
  _,M,n=r['record_id'].split('-');M,n=int(M),int(n);f=exact(n,M);need(r['modulus']==M and r['implementation_sha']==m['implementation_sha'] and r['input_hash']==m['input_hash'],'profile Subject/provenance');need(r['residues']==sorted(f) and r['fibers']==[[v,str(f[v])] for v in sorted(f)],'exact profile map')
 for e in m['datasets']:
  rs=tables[e['id']];t='power' if e['id'].startswith('power-wide-') else 'signed' if e['id']=='signed-wide' else 'saturation'
  expected={(n,M) for M in range(1001+50*int(e['id'][-2:]),1051+50*int(e['id'][-2:])) for n in range(1,101)} if t=='power' else {(n,M,p,k-p) for M in plan['signed']['moduli'] for n in plan['signed']['degrees'] for k in range(11) for p in range(k+1)} if t=='signed' else {(n,M) for M in plan['signed']['moduli'] for n in plan['signed']['degrees']}
  need(len(rs)==e['rows']==len(expected),'complete Subject count');seen=set()
  for r in rs:
   typed(r,t);n,M=r['m'],r['modulus'];key=(n,M,r['p'],r['q']) if t=='signed' else (n,M);need(key in expected and key not in seen,'expected unique Subject');seen.add(key);need(r['n']==n and r['block']==group_block(M) and r['group_family']==unit_group(M),'family/block');need(r['input_hash']==m['input_hash'] and r['implementation_sha']==m['implementation_sha'],'row provenance')
   if t=='power':
    need(r['record_id']==f'R3P-{M}-{n}','power ID');image=f'R3I-{M}-{n}';need(r['image_id']==(image if image in expected_pool else None),'profile reference')
    if image in profiles:
     f=exact(n,M);h=Counter(f.values());need(r['residue_count']==str(len(f)) and r['fiber_histogram']==[[str(x),str(c)] for x,c in sorted(h.items())] and r['zero_fiber']==str(f[0]) and r['fiber_max']==str(max(f.values())),'profile summary')
   elif t=='signed':
    p,q=r['p'],r['q'];P,S=signed(n,M);s=S[p,q];need(r['record_id']==f'R3S-{M}-{n}-{p}-{q}' and r['k']==p+q,'signed ID');need(r['residues']==sorted(s) and r['residue_count']==str(len(s)),'exact signed set');need(r['density_numerator']==str(len(s)) and r['density_denominator']==str(M) and r['density_approx']==len(s)/M,'density');need(r['pure_count']==str(len(P[p+q])) and r['gain_over_pure']==len(s)-len(P[p+q]),'gain')
   else:
    P,S=signed(n,M);best=next((k for k in range(11) if any(len(S[p,k-p])==M for p in range(k+1))),None);all_s=next((k for k in range(11) if all(len(S[p,k-p])==M for p in range(k+1))),None);tau=positive_tau(n,M);need(r['record_id']==f'R3T-{M}-{n}' and r['minimum_positive_terms']==tau and r['best_threshold_in_window']==best and r['all_splits_threshold_in_window']==all_s,'minimum threshold');need(not n or tau==max(positive_tau(n,p**a) for p,a in factor(M)),'CRT threshold')
 return {'status':'PASS','rows':48040,'profiles':55}
