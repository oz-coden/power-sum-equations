"""R4-001 bounded generation. Historical Phase 0--5 assets are read-only."""
import argparse,hashlib,itertools,json,os,platform,subprocess,tempfile,time,tracemalloc
from pathlib import Path
from powersum.v2 import Equation,Subject,properties
from powersum.search import solve,Limits
from verification.r4_001_oracle import enumerate_box
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'datasets/r4-001'
SOURCES=['experiments/r4_001.py','experiments/r4_001-spec.json','verification/r4_001_oracle.py','verification/r4_001_checker.py','analysis/r4-001-contracts.js','analysis/r4-001-app.js','analysis/r4-001.html','research/r4-001/mathematics.md','powersum/model.py','powersum/v2.py','powersum/search.py']
PARENT='datasets/phase-4/boundary-guarantees.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def bound(path):
 b=(ROOT/path).read_bytes();return {'path':path,'bytes':len(b),'sha256':sha(b)}
def measured(fn):
 tracemalloc.start();wall=time.perf_counter();cpu=time.process_time();value=fn();elapsed=time.perf_counter()-wall;peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
 if elapsed>10:raise ValueError('time cap exceeded; no complete output')
 return value,{'wall_seconds':elapsed,'cpu_seconds':time.process_time()-cpu,'peak_python_bytes':peak,'stop_reason':'complete','seconds_cap':10}
def representatives(H=34):
 for a in range(1,H+1,3):
  for b,c,d in itertools.combinations_with_replacement(range(2,a,3),3):yield a,b,c,d

def generate(preview=False):
 spec=json.loads((ROOT/'experiments/r4_001-spec.json').read_text());e=Equation(3,1,3,4);input_w=spec['provided_witness'];x,y=tuple(map(int,input_w[0])),tuple(map(int,input_w[1]));e.validate_bases(x,y)
 if e.value(x,y)!=4:raise ValueError('researcher witness fails')
 impl=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();sources={p:sha((ROOT/p).read_bytes()) for p in SOURCES}
 if not preview:
  for p in SOURCES:
   if subprocess.check_output(['git','show',impl+':'+p],cwd=ROOT)!=(ROOT/p).read_bytes():raise ValueError('commit source before formal generation: '+p)
 binding={'specification':spec,'source_hashes':sources,'parent':bound(PARENT)};input_hash=sha(canon(binding))
 def reduced():
  candidates=list(representatives());found=[z for z in candidates if z[0]**3-z[1]**3-z[2]**3-z[3]**3==4]
  if len(candidates)>10000:raise ValueError('candidate cap')
  return {'candidate_count':len(candidates),'candidate_count_H33':sum(z[0]<=33 for z in candidates),'representatives':found,'arithmetic':'Python exponentiation','coverage':'mod9/sign/order normal proof; see R4-001-COVERAGE'}
 red,rt=measured(reduced)
 def engine():
  found=[];calls=work=examined=0;s=Subject(e,height=34,quotient='side')
  for z in representatives():
   r=solve(s,'direct',bounds=[(v,v) for v in z],mode='all',limits=Limits(work=1,seconds=1,entries=8));calls+=1
   if not r['complete'] or r['stop_reason']!='complete' or r['candidate_total']!='1':raise ValueError('point replay incomplete')
   work+=int(r['work']);examined+=int(r['examined'])
   for w in r['solutions']:found.append(tuple(map(int,w[0]+w[1])))
  if calls>10000:raise ValueError('engine path cap')
  return {'algorithm':'existing direct solver on disjoint singleton representative boxes','point_boxes':calls,'work':work,'examined':examined,'representatives':found,'complete':True,'shares_reductions_with':'reduced path; not the independent oracle'}
 eng,et=measured(engine)
 oracle,ot=measured(lambda:[enumerate_box(h) for h in spec['heights']])
 if sum(b['generated_items'] for b in oracle)>10000:raise ValueError('combined oracle work cap')
 ordered=sorted({(z[0],*v) for z in red['representatives'] for v in itertools.permutations(z[1:])})
 if red['representatives']!=eng['representatives'] or ordered!=oracle[1]['ordered_solutions'] or oracle[0]['ordered_solutions']!=[z for z in ordered if max(z)<=33]:raise ValueError('independent paths disagree')
 minimum=min((max(z) for z in ordered),default=None)
 if minimum is None:raise ValueError('no witness, no minimum assertion')
 common={'schema_version':'r4-001-finite-1','research_id':'R4-001','implementation_sha':impl,'input_hash':input_hash,'preview':preview,'source_hashes':sources}
 solutions={'schema_version':'r4-001-solutions-1','subject':Subject(e,height=34).to_dict(),'ordered_solutions':[[[str(z[0])],list(map(str,z[1:]))] for z in ordered],'side_representatives':[[[str(z[0])],list(map(str,z[1:]))] for z in red['representatives']],'storage_representatives':[[[str(z[0])],list(map(str,z[1:]))] for z in red['representatives']],'exchanged_ordered_solutions':[[list(map(str,z[1:])),[str(z[0])]] for z in ordered],'complete':True,'height':'34','global_total_count':None}
 finite={**common,'specification':spec,'provided_input':{'witness':input_w,'origin':spec['origin'],'exact_powers':[str(v**3) for v in x+y],'value':str(e.value(x,y)),'properties':{**properties(e,x,y),'nonzero':True},'side':[list(map(str,side)) for side in Subject(e,quotient='side').key(x,y)],'storage':[list(map(str,side)) for side in Subject(e,quotient='storage').key(x,y)],'knownness':'researcher-provided, newly registered here; literature status and discovery priority unconfirmed'},'paths':{'reduced':red,'existing_engine':eng,'unrestricted_pair_oracle':oracle},'measurements':{'reduced':rt,'existing_engine':et,'unrestricted_pair_oracle':ot},'guarantees':{'global_existence':True,'empty_complete_box_height':'33','complete_box_height':'34','ordered_count_H33':'0','ordered_count_H34':str(len(ordered)),'side_count_H34':str(len(red['representatives'])),'storage_count_H34':str(len(red['representatives'])),'global_minimum_height':str(minimum),'global_ordered_count_lower':str(len(ordered)),'global_ordered_count_upper':None},'solutions':solutions,'environment':{'python':platform.python_version(),'platform':platform.platform()},'scope':'Global existence and minimum; finite complete counts only. No global upper bound or infinitude asserted.'}
 return finite,binding

def write(preview=False):
 finite,binding=generate(preview);OUT.mkdir(exist_ok=True);parent=json.loads((ROOT/PARENT).read_text());fpath='datasets/r4-001/finite-verification.json';sdata=(json.dumps(finite['solutions'],ensure_ascii=False,indent=2)+'\n').encode();fdata=(json.dumps(finite,ensure_ascii=False,indent=2)+'\n').encode()
 def artifact(path,data):return {'path':path,'bytes':len(data),'sha256':sha(data)}
 spec=finite['specification'];updates=[];rids=['P4-finite-boundaries-000229','P4-finite-boundaries-000276'];representative=[['34'],['14','23','29']]
 for i,rid in enumerate(rids):
  cell=next(c for c in parent['cells'] if c['record_id']==rid)
  if cell['stages'][-1]['status']!='unknown':raise ValueError('not an unknown parent')
  updates.append({'record_id':rid,'subject':cell['subject'],'stage':'r4-001','node_id':rid+':r4-001','parent_id':cell['stages'][-1]['node_id'],'previous_status':'unknown','status':'yes','guarantee_kind':'researcher_witness' if i==0 else 'exchanged_witness','witness':representative if i==0 else representative[::-1],'witness_height':'34','finite_evidence_node':'R4-001:finite:H34','finite_evidence_swap':bool(i),'minimum_height':'34','finite_counts':{'H33':'0','H34':'6','side_H34':'1','storage_H34':'1'},'global_count':{'lower':'6','upper':None},'proof_ids':['R4-001-WITNESS','R4-001-COVERAGE','R4-001-MINIMUM'] if i==0 else ['T204','R4-001-MINIMUM'],'transformation':{'kind':'same_side_permutation','source_node':'R4-001:provided','positive_indices':[0],'negative_indices':[2,0,1]} if i==0 else {'kind':'side_exchange','source_node':rids[0]+':r4-001'},'reason':'研究者提供証人と独立完全検査による存在・最小高さ' if i==0 else '左右交換の全単射による存在・最小高さ・有限全解集合の伝播'})
 roots=[{'node_id':'R4-001:provided','kind':'researcher_provided_witness','subject':updates[0]['subject'],'witness':spec['provided_witness'],'source':artifact('experiments/r4_001-spec.json',(ROOT/'experiments/r4_001-spec.json').read_bytes()),'origin':spec['origin']},{'node_id':'R4-001:finite:H34','kind':'finite_complete_verification','subject':finite['solutions']['subject'],'evidence':artifact(fpath,fdata),'guarantees':finite['guarantees']}]
 layer={'schema_version':'r4-001-boundary-1','research_id':'R4-001','implementation_sha':finite['implementation_sha'],'input_hash':finite['input_hash'],'preview':preview,'source_hashes':finite['source_hashes'],'specification':spec,'parent':binding['parent'],'finite_evidence':artifact(fpath,fdata),'roots':roots,'updates':updates,'counts':{'initial':{'yes':242,'no':298,'unknown':32},'refined':{'yes':246,'no':320,'unknown':6},'final':{'yes':250,'no':320,'unknown':2},'r4-001':{'yes':252,'no':320,'unknown':0}},'history':{'mode':'sparse append','historical_history_nodes':1716,'new_history_nodes':2,'total_history_nodes':1718,'historical_roots':6,'new_roots':2,'total_roots':8,'total_nodes':1726},'scope':'Only two formerly unknown Subjects gain global existence. Finite six is not a global count.'}
 layerdata=(json.dumps(layer,ensure_ascii=False,indent=2)+'\n').encode();manifest={'schema_version':'r4-001-manifest-1','implementation_sha':finite['implementation_sha'],'input_hash':finite['input_hash'],'preview':preview,'binding':binding,'artifacts':{'finite':artifact(fpath,fdata),'solutions':artifact('datasets/r4-001/solutions.json',sdata),'layer':artifact('datasets/r4-001/boundary-overlay.json',layerdata)},'limits':spec['limits']}
 blobs={fpath:fdata,'datasets/r4-001/solutions.json':sdata,'datasets/r4-001/boundary-overlay.json':layerdata,'datasets/r4-001/manifest.json':(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()}
 if sum(map(len,blobs.values()))>1048576:raise ValueError('serialized result cap exceeded')
 for p,b in blobs.items():
  dest=ROOT/p;temp=dest.with_suffix(dest.suffix+'.tmp');temp.write_bytes(b);os.replace(temp,dest)
 return {'status':'PASS' if not preview else 'PREVIEW','implementation_sha':finite['implementation_sha'],'minimum_height':finite['guarantees']['global_minimum_height'],'ordered_count_H34':finite['guarantees']['ordered_count_H34'],'bytes':sum(map(len,blobs.values())),'measurements':finite['measurements']}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true');a=ap.parse_args();print(json.dumps(write(a.preview)))
