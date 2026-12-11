"""Explore frozen Phase 3/4 data; no regeneration or independence relabelling."""
import gzip,hashlib,json,math,sys,time
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'research/r3-001'
def load(p):return json.loads((ROOT/p).read_bytes())
def rows(e,phase=4):
 b=gzip.decompress((ROOT/f'datasets/phase-{phase}'/e['path']).read_bytes());assert hashlib.sha256(b).hexdigest()==e['sha256'];rs=[json.loads(l) for l in b.splitlines()];assert len(rs)==e['rows'];return rs
def run():
 start=time.perf_counter();m=load('datasets/phase-4/manifest.json');sources={};powers=Counter();examples=defaultdict(list);period_checks=0;family_counts=Counter()
 def example(kind,r,e,extra=None):
  if len(examples[kind])<8:examples[kind].append({'record_id':r['record_id'],'dataset':e['id'],'dataset_sha256':e['sha256'],'values':r,'interpretation':extra})
 for e in m['datasets']:
  sources[e['id']]={'rows':e['rows'],'sha256':e['sha256'],'path':'datasets/phase-4/'+e['path']}
  if not e['id'].startswith('power-images-'):continue
  pool={r['record_id']:r for r in rows(e['image_pool'])};features={}
  for key,r in pool.items():
   a=set(r['residues']);features[key]=a=={(-v)%r['modulus'] for v in a}
  for r in rows(e):
   powers['all']+=1;powers[r['modulus_kind']]+=1
   assert r['residue_count']==r['theory_count'] and r['difference']=='0'
   if r['m']==0:powers['degree_zero']+=1;continue
   powers['positive_degree']+=1;uniform=len(r['fiber_sizes'])==1;bijective=int(r['residue_count'])==r['modulus'];sym=features[r['image_id']]
   powers['uniform_nonempty_fibers']+=uniform;powers['permutations']+=bijective;powers['uniform_nonpermutation']+=uniform and not bijective
   powers['zero_is_maximum']+=r['zero_fiber']==r['fiber_max'];powers['nonzero_peak_exceeds_zero']+=int(r['fiber_max'])>int(r['zero_fiber'])
   powers['sign_symmetric']+=sym;powers['even_sign_symmetric']+=sym and r['m']%2==0
   if uniform and not bijective:example('uniform_does_not_imply_permutation',r,e)
   if int(r['fiber_max'])>int(r['zero_fiber']):example('zero_is_not_always_peak',r,e)
   if sym and r['m']%2==0:example('even_degree_can_be_sign_symmetric',r,e)
   if r['m']>=r['eventual_start']:
    least=2**len(r['factorization']);assert (int(r['residue_count'])==least)==(r['m']%r['function_period']==0);period_checks+=1
    if int(r['residue_count'])==least:example('minimum_image_marks_carmichael_multiples',r,e,{'minimum':least})
   family_counts[tuple(tuple(v) for v in r['factorization'])]+=1
 signed_e=next(e for e in m['datasets'] if e['id']=='signed-reach');signed=rows(signed_e);groups=defaultdict(list);gain=[];same_density_different=0;symmetric_checks=0
 for r in signed:groups[r['n'],r['modulus'],r['k']].append(r)
 for key,rs in groups.items():
  pure=next(r for r in rs if r['q']==0)
  for r in rs:
   if r['negation_invariant']:assert r['residues']==pure['residues'];symmetric_checks+=1
   if r['p'] and r['q']:
    gain.append((int(r['residue_count'])-int(pure['residue_count']),r,pure))
  for i,a in enumerate(rs):
   for b in rs[i+1:]:
    if a['residue_count']==b['residue_count'] and a['residues']!=b['residues']:
     same_density_different+=1
     if a['p']>=a['q'] and b['p']>=b['q']:example('same_density_different_sets',a,signed_e,{'other_record':b['record_id'],'other_p':b['p'],'other_q':b['q'],'other_residues':b['residues']})
 for delta,r,pure in sorted(gain,key=lambda t:(-t[0],t[1]['record_id']))[:8]:example('mixed_sign_gain',r,signed_e,{'gain':delta,'pure_record':pure['record_id'],'pure_residues':pure['residues']})
 sat_e=next(e for e in m['datasets'] if e['id']=='saturation');sat=rows(sat_e);positive_sat=[r for r in sat if r['n']]
 for r in sorted(positive_sat,key=lambda r:-(r['universal_upper']-r['minimum_positive_terms']))[:8]:example('universal_saturation_bound_slack',r,sat_e)
 families_e=next(e for e in m['datasets'] if e['id']=='constant-families');families=rows(families_e)
 for r in sorted(families,key=lambda r:-int(r['largest_gap']))[:8]:example('finite_support_large_gap',r,families_e)
 window_e=next(e for e in m['datasets'] if e['id']=='constant-window');window=rows(window_e);idx={(r['n'],r['p'],r['q'],r['H'],r['c']):r for r in window};balanced=0
 for r in window:
  if r['p']==r['q']:
   other=idx[r['n'],r['p'],r['q'],r['H'],str(-int(r['c']))];assert other['count']==r['count'] and other['minimum_height']==r['minimum_height'];balanced+=1
 for r in sorted([r for r in window if int(r['count'])],key=lambda r:(-int(r['minimum_height'] or 0),r['record_id']))[:8]:example('finite_window_minimum_height',r,window_e)
 pred=[]
 for e in m['datasets']:
  if e['id'].startswith('constant-images-'):
   rs=rows(e);pred.append({'degree':rs[0]['n'],'support_rows':len(rs),'preimage_count_sum':str(sum(int(r['count']) for r in rs)),'primitive_sum':str(sum(int(r['primitive_count']) for r in rs)),'cancellation_free_sum':str(sum(int(r['cancellation_free_count']) for r in rs)),'dataset_sha256':e['sha256']})
 result={'schema_version':'r3-001-existing-1','phase4_manifest_sha256':hashlib.sha256((ROOT/'datasets/phase-4/manifest.json').read_bytes()).hexdigest(),'sources':sources,'power_summary':dict(powers),'cardinality_period_minimum_checks':period_checks,'signed':{'rows':len(signed),'same_density_different_set_pairs_including_exchange':same_density_different,'symmetric_sign_split_checks':symmetric_checks,'largest_gain':max(d for d,_,_ in gain)},'saturation':{'rows':len(sat),'positive':len(positive_sat),'max_exact_threshold':max(r['minimum_positive_terms'] for r in positive_sat)},'finite':{'families':len(families),'window_rows':len(window),'zero_count_window_rows':sum(r['count']=='0' for r in window),'balanced_symmetry_checks':balanced,'predicate_sums':pred},'examples':dict(examples),'wall_seconds':time.perf_counter()-start,'scope':'existing exploratory data, not newly held-out observations; supports and fixed windows are distinct'}
 OUT.mkdir(exist_ok=True);(OUT/'existing-analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k in ['power_summary','signed','saturation','finite','cardinality_period_minimum_checks','wall_seconds']},ensure_ascii=False))
if __name__=='__main__':run()
