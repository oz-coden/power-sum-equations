"""Cross-phase exploratory checks on already observed, hash-frozen datasets."""
import gzip,hashlib,json
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run():
 manifests={p:json.loads((ROOT/f'datasets/phase-{p}/manifest.json').read_text()) for p in [3,4]};sources={};tables={}
 for phase in [3,4]:
  for e in manifests[phase]['datasets']:
   if phase==3 and e['id'] in ['power-residues','reachable-residues','constant-fibers','constant-classes','fiber-frequency','image-growth'] or phase==4 and e['id']=='signed-reach':
    raw=gzip.decompress((ROOT/f'datasets/phase-{phase}'/e['path']).read_bytes());assert hashlib.sha256(raw).hexdigest()==e['sha256'];tables[phase,e['id']]=[json.loads(l) for l in raw.splitlines()];sources[f'P{phase}:{e["id"]}']={'sha256':e['sha256'],'rows':e['rows']}
 fibers=defaultdict(list);freq=defaultdict(list)
 key=lambda r:(r['n'],r['p'],r['q'],r['H'])
 for r in tables[3,'constant-fibers']:fibers[key(r)].append(r)
 for r in tables[3,'fiber-frequency']:freq[key(r)].append(r)
 for k,rows in fibers.items():
  assert sum(int(r['count']) for r in rows)==int(rows[0]['candidate_total'])
  assert sum(int(r['fiber_size'])*int(r['constants_with_size']) for r in freq[k])==int(rows[0]['candidate_total'])
  if k[0]==0:assert len(rows)==1 and rows[0]['c']==str(k[1]-k[2])
 classes=defaultdict(list)
 for r in tables[3,'constant-classes']:classes[key(r)+(r['modulus'],)].append(r)
 for rs in classes.values():assert sum(int(r['tuple_count']) for r in rs)==int(rs[0]['candidate_total'])
 monotone=0;by_condition=defaultdict(list)
 for r in tables[3,'image-growth']:by_condition[r['n'],r['p'],r['q']].append(r)
 for rs in by_condition.values():
  rs.sort(key=lambda r:r['H'])
  for a,b in zip(rs,rs[1:]):assert int(a['distinct_constants'])<=int(b['distinct_constants']) and int(a['density_numerator'])<=int(b['density_numerator']);monotone+=1
 # Intersection comparisons reuse frozen data, not another full mathematical experiment.
 old={(r['n'],r['p'],r['q'],r['modulus']):r['residues'] for r in tables[3,'reachable-residues']};signed_matches=0
 for r in tables[4,'signed-reach']:
  k=(r['n'],r['p'],r['q'],r['modulus'])
  if k in old:assert old[k]==r['residues'];signed_matches+=1
 examples=sorted(tables[3,'image-growth'],key=lambda r:-int(r['largest_internal_gap']))[:3]
 result={'schema_version':'r3-001-phase3-analysis-1','sources':sources,'fiber_support_rows':len(tables[3,'constant-fibers']),'finite_families':len(fibers),'weighted_frequency_partitions_checked':len(freq),'congruence_class_partitions_checked':len(classes),'height_inclusion_pairs':monotone,'cross_phase_signed_intersection_rows':signed_matches,'gap_examples':examples,'interpretation':'Support tables omit zero fibers; class tables include zero classes. Totals count the same fixed tuples, not independent observations. Height inclusion is checked in fixed windows, not an expanding-range density assertion.','observation_status':'old-data analysis; not a prospective holdout test'}
 (ROOT/'research/r3-001/phase3-analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['sources','gap_examples','interpretation','observation_status']}))
if __name__=='__main__':run()
