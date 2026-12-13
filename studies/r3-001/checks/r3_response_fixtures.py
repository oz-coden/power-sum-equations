"""Rehashed semantic fixtures shared by Python, JS and real-HTTP regressions.
No producer imports. CSV and JSONL transfers and saved view provenance are rebound.
"""
import copy,csv,gzip,hashlib,io,json
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
KINDS=[
 'empty sum','same count wrong set','wrong sign','wrong density numerator','wrong density denominator','wrong approximate density',
 'threshold 1 to 2','nonminimal threshold','too small threshold','zero degree saturation','CRT threshold mismatch',
 'other degree profile','other modulus profile','unknown profile','profile ID Subject mismatch','duplicate profile ID','wrong profile count','fiber mass','wrong zero fiber','wrong maximum fiber','same size wrong image','profile provenance','profile missing',
 'signed row missing','saturation dataset missing','degree 99','duplicate dataset','unknown dataset','wrong shard','modulus outside','family missing','sign split missing','saturation Subject missing','same count duplicate Subject','record ID only','required field missing','wrong field type','wrong block','pilot declared allocated','unexecuted range declared complete','missing power row','source provenance',
]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
@lru_cache(None)
def inputs(root=ROOT):
 m=json.loads((root/'datasets/r3-001/manifest.json').read_text());tables={e['id']:[json.loads(l) for l in gzip.decompress((root/'datasets/r3-001'/e['path']).read_bytes()).splitlines()] for e in [*m['datasets'],*m['auxiliary_pools']]};return m,tables
def fixture(kind,root=ROOT):
 original,tables=inputs(root);m=copy.deepcopy(original);changes={};target='signed-wide'
 if any(s in kind for s in ['profile','fiber','image']) or kind in ['wrong shard','modulus outside','record ID only','required field missing','wrong field type','wrong block','missing power row','source provenance']:target='image-pool' if kind in ['profile ID Subject mismatch','duplicate profile ID','wrong profile count','fiber mass','wrong zero fiber','wrong maximum fiber','same size wrong image','profile provenance','profile missing'] else 'power-wide-00'
 if 'threshold' in kind or kind in ['zero degree saturation','saturation Subject missing']:target='saturation-wide'
 if kind not in ['saturation dataset missing','duplicate dataset','unknown dataset','pilot declared allocated','unexecuted range declared complete']:
  rs=changes[target]=copy.deepcopy(tables[target]);find=lambda **keys:next(r for r in rs if all(r[k]==v for k,v in keys.items()))
  if kind=='empty sum':find(record_id='R3S-7-0-0-0')['residues']=[1]
  elif kind=='same count wrong set':find(record_id='R3S-7-6-2-0')['residues']=[0,1,6]
  elif kind=='wrong sign':find(record_id='R3S-7-6-2-0')['residues']=[0,5,6]
  elif kind=='wrong density numerator':rs[0]['density_numerator']='2'
  elif kind=='wrong density denominator':rs[0]['density_denominator']='8'
  elif kind=='wrong approximate density':rs[0]['density_approx']=.5
  elif kind=='threshold 1 to 2':find(record_id='R3T-7-1')['minimum_positive_terms']=2
  elif kind=='nonminimal threshold':find(record_id='R3T-16-2')['minimum_positive_terms']+=1
  elif kind=='too small threshold':find(record_id='R3T-7-6')['minimum_positive_terms']=5
  elif kind=='zero degree saturation':rs[0]['minimum_positive_terms']=1
  elif kind=='CRT threshold mismatch':find(record_id='R3T-9-2')['minimum_positive_terms']+=1
  elif kind=='other degree profile':rs[0]['image_id']='R3I-1001-2'
  elif kind=='other modulus profile':rs[0]['image_id']='R3I-1024-1'
  elif kind=='unknown profile':rs[0]['image_id']='R3I-1001-99'
  elif kind=='profile ID Subject mismatch':rs[0]['modulus']=1024
  elif kind=='duplicate profile ID':rs[1]=copy.deepcopy(rs[0])
  elif kind=='wrong profile count':rs[0]['residues'].pop();rs[0]['fibers'].pop()
  elif kind=='fiber mass':rs[0]['fibers'][0][1]='2'
  elif kind=='wrong zero fiber':rs[0]['fibers'][0][1]='0'
  elif kind=='wrong maximum fiber':rs[0]['fibers'][-1][1]='9'
  elif kind=='same size wrong image':r=find(record_id='R3I-1024-2');r['residues'][1]=2
  elif kind=='profile provenance':rs[0]['input_hash']='0'*64
  elif kind=='profile missing':rs.pop()
  elif kind in ['signed row missing','sign split missing','saturation Subject missing','missing power row']:rs.pop()
  elif kind=='degree 99':rs[0]['n']=rs[0]['m']=99;rs[0]['record_id']='R3S-7-99-0-0'
  elif kind=='wrong shard':rs[0]['modulus']=1051;rs[0]['record_id']='R3P-1051-1'
  elif kind=='modulus outside':rs[0]['modulus']=1401;rs[0]['record_id']='R3P-1401-1'
  elif kind=='family missing':rs[:]=[r for r in rs if (r['m'],r['modulus'])!=(0,7)]
  elif kind=='same count duplicate Subject':rs[1]=copy.deepcopy(rs[0])
  elif kind=='record ID only':rs[0]['record_id']='R3P-1001-2'
  elif kind=='required field missing':rs[0].pop('modulus_kind')
  elif kind=='wrong field type':rs[0]['m']=True
  elif kind=='wrong block':rs[0]['block']='discovery' if rs[0]['block']=='holdout' else 'holdout'
  elif kind=='source provenance':rs[0]['implementation_sha']='0'*40
 else:
  if kind=='saturation dataset missing':m['datasets']=[e for e in m['datasets'] if e['id']!='saturation-wide']
  elif kind=='duplicate dataset':m['datasets'].append(copy.deepcopy(m['datasets'][0]))
  elif kind=='unknown dataset':e=copy.deepcopy(m['datasets'][0]);e['id']='power-wide-08';m['datasets'].append(e)
  elif kind=='pilot declared allocated':m['specification']['mode']='pilot1000'
  elif kind=='unexecuted range declared complete':m['completed_power_conditions']=50000;m['unexecuted_power_moduli']=[1501,1500]
 blobs={}
 for ident,rs in changes.items():
  e=next(e for e in [*m['datasets'],*m['auxiliary_pools']] if e['id']==ident);raw=b''.join(canonical(r)+b'\n' for r in rs);packed=gzip.compress(raw,mtime=0);buf=io.StringIO();writer=csv.DictWriter(buf,fieldnames=e['fields'],lineterminator='\n');writer.writeheader();writer.writerows({k:json.dumps(v,separators=(',',':'),ensure_ascii=False) if isinstance(v,(list,dict,bool)) or v is None else v for k,v in r.items()} for r in rs);csvraw=buf.getvalue().encode();e.update(rows=len(rs),bytes=len(raw),compressed_bytes=len(packed),sha256=sha(raw),csv_sha256=sha(csvraw));blobs[e['path']]=packed;blobs[e['csv']]=gzip.compress(csvraw,mtime=0)
 if 'image-pool' in changes:
  for e in m['datasets']:
   if e['id'].startswith('power-wide-'):e['image_pool']=copy.deepcopy(m['auxiliary_pools'][0])
 m['total_rows']=sum(e['rows'] for e in m['datasets']);m['input_hash']=sha(canonical({'specification':m['specification'],'sources':m['source_hashes']}));blobs['manifest.json']=canonical(m)
 eid=target if target!='image-pool' and any(e['id']==target for e in m['datasets']) else m['datasets'][0]['id'];e=next(e for e in m['datasets'] if e['id']==eid);presets=json.loads((root/'research/r3-001/presets.json').read_text());view=copy.deepcopy(next(p['view'] for p in presets if p['view']['dataset']==eid));view.update(filters={},query='',selected_record_id=None);view['provenance'].update(dataset_sha256=e['sha256'],rows=e['rows'],input_hash=m['input_hash']);return m,changes,blobs,view
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True);specs=[]
 for kind in KINDS:
  m,changed,blobs,view=fixture(kind);d=a.output/kind.replace(' ','-');d.mkdir(exist_ok=True)
  for path,b in blobs.items():(d/path).write_bytes(b)
  (d/'view.json').write_text(json.dumps(view));specs.append({'kind':kind,'directory':d.name,'changed':list(changed)})
 (a.output/'fixtures.json').write_text(json.dumps(specs));print(json.dumps({'fixtures':len(specs)}))
