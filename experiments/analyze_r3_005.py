"""Block interpretation; arithmetic already checked all blocks, not statistical blindness."""
import argparse,gzip,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def analyze(block):
 D=ROOT/'datasets/r3-005';F=[json.loads(l) for l in gzip.decompress((D/'families.jsonl.gz').read_bytes()).splitlines()];F=[r for r in F if r['block']==block];S=[json.loads(l) for l in gzip.decompress((D/'collisions.jsonl.gz').read_bytes()).splitlines()];S=[r for r in S if r['block']==block];groups={};fails=[];nonconcave=[]
 for r in S:groups.setdefault((r['family_id'],r['k']),{})[r['p']]=r
 for (rid,k),rs in groups.items():
  g=[rs[min(p,k-p)]['image_count'] for p in range(k+1)]
  if any(g[p]>g[p+1] for p in range(k//2)):fails.append([rid,k,'monotonic'])
  if g[k//2]<max(g):fails.append([rid,k,'balanced'])
  if min(g)<g[0]:fails.append([rid,k,'nondecrease'])
  if any(g[p+2]-2*g[p+1]+g[p]>0 for p in range(k-1)):nonconcave.append([rid,k])
 return {'block':block,'manifest_sha256':hashlib.sha256((D/'manifest.json').read_bytes()).hexdigest(),'families':len(F),'split_rows':len(S),'failures':fails,'nonconcave_cells':nonconcave,'triple_positive_rows':sum(r['triple_count']>0 for r in S),'pair_excess_unequal_rows':sum(r['pair_count']!=r['excess'] for r in S),'all_norm_thresholds_hold':all(r['T']==r['norm_T'] and r['E']==(2*r['T']+2)//3 and r['U']==r['T'] for r in F),'notice':'predeclared interpretation blocks; arithmetic already inspected both blocks; no statistical-independence or full blindness claim'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('block',choices=['discovery','confirmation','comparison']);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=analyze(a.block);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
