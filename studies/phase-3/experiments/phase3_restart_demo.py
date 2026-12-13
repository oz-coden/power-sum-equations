#!/usr/bin/env python3
"""Bounded checkpoint demonstration; output evidence goes to the selected path."""
import argparse,hashlib,json,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from powersum.v2 import Equation,Subject
from powersum.search import solve
from operations.search_runs import run

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    s=Subject(Equation(2,2,2,0),4,'storage');sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    hashes={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['powersum/search.py','operations/search_runs.py','verification/search_checker.py']}
    observations=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'checkpoint.json'
        for cap in [0,1,1,1,1,1]:
            t=time.perf_counter();r=run(s,path,implementation_sha=sha,input_hashes=hashes,width=1,stop_after=cap)
            observations.append({'new_shard_cap':cap,'completed_shards':len(r['completed']),'complete':r['complete'],'stop_reason':r['stop_reason'],'elapsed_seconds':time.perf_counter()-t,'checkpoint_seconds':r['checkpoint_seconds']})
        actual=sorted(w for result in r['completed'] for w in result['solutions'])
        assert actual==solve(s,'direct')['solutions']
        result={'status':'PASS','subject':s.to_dict(),'implementation_sha':sha,'source_hashes':hashes,'observations':observations,'final_solution_count':str(len(actual)),'coverage':r['coverage']}
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','complete':r['complete'],'resumes':len(observations)}))
