"""Fixed-block interpretations; no blindness or statistical-independence claim."""
import argparse,gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def analyze(block):
 D=ROOT/'datasets/r3-004';rows=[json.loads(l) for l in gzip.decompress((D/'families.jsonl.gz').read_bytes()).splitlines()];rs=[r for r in rows if r['block']==block];ss=[json.loads(l) for l in gzip.decompress((D/'signed.jsonl.gz').read_bytes()).splitlines()];ss=[r for r in ss if r['block']==block]
 return {'block':block,'manifest_sha256':hashlib.sha256((D/'manifest.json').read_bytes()).hexdigest(),'family_rows':len(rs),'signed_rows':len(ss),'H01_counterexamples':[r['record_id'] for r in rs if r['prime_class'] and not r['candidate_E_holds']],'H02_counterexamples':[r['record_id'] for r in rs if r['prime_class'] and not r['candidate_frontier_holds']],'U_ne_T':[r['record_id'] for r in rs if r['tau_all']!=r['tau_plus']],'cardinality_failures':{key:[{'record_id':r['record_id'],'k':k} for r in rs for k in r['failures'][key]] for key in ['balanced','nondecrease','monotonic']},'maximum_gap':max(r['tau_plus']-r['tau_exists'] for r in rs),'easy_less_than_fixed':sum(r['easy_measured']<r['tau_exists'] for r in rs),'notice':'block is predeclared analysis order, not statistical independence; all earlier datasets observed; arithmetic checker checked both blocks before interpretation'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('block',choices=['discovery','confirmation','observed_comparison']);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=analyze(a.block);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
