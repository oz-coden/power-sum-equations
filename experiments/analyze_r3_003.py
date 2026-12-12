"""Describe fixed blocks without reclassifying old observations as blind evidence."""
import argparse,gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def analyze(block):
 D=ROOT/'datasets/r3-003';man=json.loads((D/'manifest.json').read_text());rows=[json.loads(x) for x in gzip.decompress((D/'families.jsonl.gz').read_bytes()).splitlines()];rs=[r for r in rows if r['block']==block];ids={r['record_id'] for r in rs};crt=[json.loads(x) for x in gzip.decompress((D/'crt.jsonl.gz').read_bytes()).splitlines()];crt=[r for r in crt if r['family_id'] in ids]
 result={'block':block,'manifest_sha256':hashlib.sha256((D/'manifest.json').read_bytes()).hexdigest(),'representatives':len(rs),'logical_degrees':sum(len(r['equivalent_degrees']) for r in rs),'signed_cells':sum(sum(map(len,r['sets_before_tau_all'])) for r in rs),'adjacent_comparisons':sum(sum(k//2 for k in range(r['tau_all'])) for r in rs),'failures':{k:[{'record_id':r['record_id'],'modulus':r['modulus'],'m':r['m'],'k':v} for r in rs for v in r['failures'][k]] for k in ['balanced','nondecrease','monotonic']},'h07_failures':[r['record_id'] for r in rs if r['tau_all']!=r['tau_plus']],'h08_failures':[r['record_id'] for r in rs if r['tau_plus']-r['tau_exists']>1],'crt_conditions':len(crt),'h01_failures':[r['record_id'] for r in crt if not r['h01_holds']],'gap_histogram':{},'different_sets_same_cardinality':0,'largest_pure_threshold':max(r['tau_plus'] for r in rs),'notice':'finite local complete profiles; no universal hypothesis proven; not statistical independence'}
 for r in rs:
  gap=str(r['tau_plus']-r['tau_exists']);result['gap_histogram'][gap]=result['gap_histogram'].get(gap,0)+1
  for ss in r['sets_before_tau_all']:
   pure=int(ss[-1],16)
   result['different_sets_same_cardinality']+=sum(int(v,16)!=pure and int(v,16).bit_count()==pure.bit_count() for v in ss)
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('block',choices=['discovery','confirmation']);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=analyze(a.block);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
