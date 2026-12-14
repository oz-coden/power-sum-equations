"""Independent R4-001 evidence and sparse-update checks. Standard library only.

No imports from generator, search engine, Subject API or its pair oracle.
The finite oracle below partitions (a,c)|(b,d), unlike the producer oracle.
"""
import hashlib,itertools,json,re,subprocess,time
from collections import defaultdict,Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE_PATHS=['experiments/r4_001.py','experiments/r4_001-spec.json','verification/r4_001_oracle.py','verification/r4_001_checker.py','analysis/r4-001-contracts.js','analysis/r4-001-app.js','analysis/r4-001.html','research/r4-001/mathematics.md','powersum/model.py','powersum/v2.py','powersum/search.py']
TARGETS=['P4-finite-boundaries-000229','P4-finite-boundaries-000276']
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def natural(s):return type(s) is str and re.fullmatch(r'0|[1-9][0-9]*',s) is not None

def full_box(H):
 need(type(H) is int and 0<=H<=34,'finite oracle height')
 table=[v*v*v for v in range(H+1)];right=defaultdict(list);items=0;started=time.perf_counter()
 for b in range(H+1):
  for d in range(H+1):right[4+table[b]+table[d]].append((b,d));items+=1
 out=[]
 for a in range(H+1):
  for c in range(H+1):
   items+=2
   for b,d in right.get(table[a]-table[c],()):out.append((a,b,c,d));items+=1
 need(items<=10000 and time.perf_counter()-started<=10,'oracle resource cap')
 need(len(out)==len(set(out)),'oracle duplicates')
 return sorted(out),items

def valid_subject(s):
 need(type(s) is dict and set(s)=={'schema_version','zero_power','equation','domain','height','quotient','filters'},'Subject fields')
 e=s['equation'];need(type(e) is dict and set(e)=={'n','p','q','c'} and all(type(e[k]) is int for k in ['n','p','q']) and type(e['c']) is str,'exact equation types')
 need(s['schema_version']=='2' and s['zero_power']=='one' and s['domain']=='nonnegative' and s['quotient']=='ordered' and (s['height'] is None or natural(s['height'])),'Subject semantics')
 need(type(s['filters']) is dict and set(s['filters'])=={'nonzero','primitive','nontrivial','cancellation_reduced','indecomposable'} and all(v is False for v in s['filters'].values()),'unrestricted Subject')

def witness(w,s):
 valid_subject(s)
 need(type(w) is list and len(w)==2 and all(type(a) is list for a in w),'witness arrays')
 e=s['equation'];need(len(w[0])==e['p'] and len(w[1])==e['q'],'witness terms')
 need(all(natural(v) for v in w[0]+w[1]),'nonnegative exact witness')
 x,y=[list(map(int,a)) for a in w];need(sum(v*v*v for v in x)-sum(v*v*v for v in y)==int(e['c']) and e['n']==3,'witness arithmetic/degree')
 if s['height'] is not None:need(all(v<=int(s['height']) for v in x+y),'finite witness bound')
 return x,y

def semantic(finite,layer,parent,source_input):
 need(finite['schema_version']=='r4-001-finite-1' and layer['schema_version']=='r4-001-boundary-1','versions')
 need(finite['preview'] is False and layer['preview'] is False,'uncommitted preview is not accepted')
 need(source_input['equation']=={'n':3,'p':1,'q':3,'c':'4'} and source_input['heights']==[33,34],'input family')
 need(source_input['provided_witness']==[['34'],['23','29','14']],'researcher input identity')
 need(finite['specification']==source_input and layer['specification']==source_input,'specification identity')
 need(all(type(source_input['equation'][k]) is int for k in ['n','p','q']),'input exact integer types')
 original={c['record_id']:c for c in parent['cells']};need(len(original)==572 and len(parent['cells'])==572,'parent coverage')
 need({r for r,c in original.items() if c['stages'][-1]['status']=='unknown'}==set(TARGETS),'parent unknown scope')
 expected={};work=0
 for H in (33,34):expected[H],n=full_box(H);work+=n
 need(work<=10000,'combined independent work cap')
 encoded=lambda z:[list(map(str,z[:1])),list(map(str,z[1:]))]
 enc=[encoded(z) for z in expected[34]];side=sorted({((z[0],),tuple(sorted(z[1:]))) for z in expected[34]});side_encoded=[[list(map(str,x)),list(map(str,y))] for x,y in side]
 sols=finite['solutions'];need(sols['ordered_solutions']==enc,'complete ordered set differs')
 need(sols['side_representatives']==side_encoded and sols['storage_representatives']==side_encoded,'quotient sets')
 need(sols['exchanged_ordered_solutions']==[w[::-1] for w in enc],'exchanged complete set')
 subject=original[TARGETS[0]]['subject'];need(sols['subject']=={**subject,'height':'34'} and sols['height']==sols['subject']['height'] and sols['complete'] is True and sols['global_total_count'] is None,'solution scope')
 minimum=min(max(z) for z in expected[34]);g=finite['guarantees'];need(g['global_existence'] is True,'existence boolean')
 need(not expected[33] and g=={'global_existence':True,'empty_complete_box_height':'33','complete_box_height':'34','ordered_count_H33':'0','ordered_count_H34':str(len(enc)),'side_count_H34':str(len(side)),'storage_count_H34':str(len(side)),'global_minimum_height':str(minimum),'global_ordered_count_lower':str(len(enc)),'global_ordered_count_upper':None},'finite/global/minimum guarantee')
 provided=finite['provided_input'];need(provided['witness']==source_input['provided_witness'] and provided['value']=='4','provided provenance')
 x,y=witness(provided['witness'],subject);gcd=__import__('math').gcd(*x,*y)
 need(provided['exact_powers']==[str(v*v*v) for v in x+y],'exact powers')
 terms=[v*v*v for v in x]+[-v*v*v for v in y]
 indecomp=all(sum(terms[i] for i in subset)!=0 for k in range(1,4) for subset in itertools.combinations(range(4),k))
 attrs={'gcd':gcd,'primitive':gcd==1,'nontrivial':True,'cancellation_reduced':not bool(set(x)&set(y)),'indecomposable':indecomp,'height':max(x+y),'nonzero':any(x+y)}
 need(provided['properties']==attrs and provided['side']==side_encoded[0] and provided['storage']==side_encoded[0],'properties/normal form')
 paths=finite['paths'];need(paths['reduced']['candidate_count']==1001 and paths['reduced']['candidate_count_H33']==715,'reduced coverage size')
 need(paths['reduced']['representatives']==[[*map(int,side_encoded[0][0]+side_encoded[0][1])]],'reduced result')
 need(paths['existing_engine']['representatives']==paths['reduced']['representatives'] and paths['existing_engine']['point_boxes']==1001 and paths['existing_engine']['examined']==1001 and paths['existing_engine']['complete'] is True,'existing solver replay')
 for rec,H in zip(paths['unrestricted_pair_oracle'],[33,34]):
  need(rec['height']==H and rec['logical_box_tuples']==str((H+1)**4) and rec['left_partial_tuples']==rec['right_partial_tuples']==rec['lookups']==(H+1)**2 and rec['ordered_solutions']==[list(z) for z in expected[H]] and rec['matched_tuples']==len(expected[H]) and rec['complete'] is True and rec['stop_reason']=='complete','producer oracle coverage')
  need(rec['generated_items']==3*(H+1)**2+len(expected[H]),'producer work accounting')
 need(layer['history']=={'mode':'sparse append','historical_history_nodes':1716,'new_history_nodes':2,'total_history_nodes':1718,'historical_roots':6,'new_roots':2,'total_roots':8,'total_nodes':1726},'sparse history accounting')
 roots=layer['roots'];need(len(roots)==2 and {r['node_id'] for r in roots}=={'R4-001:provided','R4-001:finite:H34'},'new roots')
 rp=next(r for r in roots if r['node_id']=='R4-001:provided');rf=next(r for r in roots if r['node_id']=='R4-001:finite:H34')
 need(rp['subject']==subject and rp['witness']==source_input['provided_witness'] and rp['origin']==source_input['origin'] and rp['kind']=='researcher_provided_witness','provided root')
 need(rf['subject']==sols['subject'] and rf['guarantees']==g and rf['kind']=='finite_complete_verification','finite root')
 need(len(layer['updates'])==2 and [u['record_id'] for u in layer['updates']]==TARGETS,'exact update coverage')
 current={rid:c['stages'][-1]['status'] for rid,c in original.items()};newnodes=set()
 for i,u in enumerate(layer['updates']):
  rid=TARGETS[i];old=original[rid];need(u['subject']==old['subject'] and u['parent_id']==old['stages'][-1]['node_id'] and u['node_id']==rid+':r4-001' and u['stage']=='r4-001' and u['previous_status']=='unknown' and u['status']=='yes','update Subject/parent/transition')
  need(u['node_id'] not in newnodes,'node duplicate');newnodes.add(u['node_id']);witness(u['witness'],u['subject'])
  need(u['finite_evidence_node']=='R4-001:finite:H34' and type(u['finite_evidence_swap']) is bool and u['finite_evidence_swap']==bool(i),'finite propagation binding')
  need(u['minimum_height']==str(minimum) and u['witness_height']=='34' and u['finite_counts']=={'H33':'0','H34':str(len(enc)),'side_H34':str(len(side)),'storage_H34':str(len(side))} and u['global_count']=={'lower':str(len(enc)),'upper':None},'global/finite scope')
  if i==0:
   need(u['proof_ids']==['R4-001-WITNESS','R4-001-COVERAGE','R4-001-MINIMUM'] and u['transformation']=={'kind':'same_side_permutation','source_node':'R4-001:provided','positive_indices':[0],'negative_indices':[2,0,1]} and u['witness']==side_encoded[0] and u['guarantee_kind']=='researcher_witness','permutation provenance')
  else:
   need(u['proof_ids']==['T204','R4-001-MINIMUM'] and u['transformation']=={'kind':'side_exchange','source_node':TARGETS[0]+':r4-001'} and u['witness']==layer['updates'][0]['witness'][::-1] and u['guarantee_kind']=='exchanged_witness','swap provenance')
  need(type(u['reason']) is str and u['reason'],'update reason');current[rid]='yes'
 need(all(type(v) is int for tally in layer['counts'].values() for v in tally.values()),'status count types')
 counts={k:dict(Counter(c['stages'][i]['status'] for c in original.values())) for i,k in enumerate(['initial','refined','final'])};counts['r4-001']=dict(Counter(current.values()));counts['r4-001']['unknown']=0
 need(layer['counts']==counts and counts['r4-001']=={'yes':252,'no':320,'unknown':0},'all 572 current statuses')
 need(sum(current[rid]!=c['stages'][-1]['status'] for rid,c in original.items())==2,'unrelated 570 changed')
 return {'status':'PASS','logical_box_H33':34**4,'logical_box_H34':35**4,'independent_generated_items':work,'ordered_H33':len(expected[33]),'ordered_H34':len(enc),'side_H34':len(side),'minimum_height':minimum,'unchanged_cells':570,'counts':counts,'history_nodes':1718,'roots':8,'global_total_count':'unknown'}

def check(root=ROOT):
 load=lambda p:json.loads((root/p).read_text());m=load('datasets/r4-001/manifest.json');need(m['schema_version']=='r4-001-manifest-1' and m['preview'] is False,'formal manifest required')
 b=m['binding'];need(set(b['source_hashes'])==set(SOURCE_PATHS),'source set')
 need(sha(canonical(b))==m['input_hash'],'input hash')
 for path,h in b['source_hashes'].items():
  need(sha(subprocess.check_output(['git','show',m['implementation_sha']+':'+path],cwd=root))==h,'generation source hash')
 def artifact(e):
  need(e['path'].startswith(('datasets/r4-001/','datasets/phase-4/','experiments/')) and '..' not in e['path'].split('/'),'artifact path')
  raw=(root/e['path']).read_bytes();need(type(e['bytes']) is int and len(raw)==e['bytes'] and sha(raw)==e['sha256'],'artifact bytes/hash');return json.loads(raw)
 parent=artifact(b['parent']);f=artifact(m['artifacts']['finite']);l=artifact(m['artifacts']['layer']);s=artifact(m['artifacts']['solutions'])
 need(s==f['solutions'] and l['parent']==b['parent'] and l['finite_evidence']==m['artifacts']['finite'],'artifact links')
 for d in [f,l]:need(d['implementation_sha']==m['implementation_sha'] and d['input_hash']==m['input_hash'] and d['source_hashes']==b['source_hashes'],'consistent provenance')
 need(f['specification']==b['specification'],'bound specification')
 need(l['roots'][0]['source']['path']=='experiments/r4_001-spec.json','input source path');inp=artifact(l['roots'][0]['source']);need(inp==b['specification'],'provided input source')
 need(l['roots'][1]['evidence']==m['artifacts']['finite'],'finite evidence root path')
 return semantic(f,l,parent,inp)
if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False))
