#!/usr/bin/env python3
"""Author-side integrated regression, finite replay and component formal checks."""
import argparse,hashlib,json,platform,subprocess,sys,tempfile,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--cff-schema',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();checks=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        commands=[[sys.executable,'verification/run_phase2.py','--cff-schema',str(a.cff_schema),'--output',str(tmp/'old.json')],
                  [sys.executable,'-m','unittest','verification.test_phase3','verification.test_phase3_analysis','verification.test_analysis_numeric','-v'],
                  [sys.executable,'verification/check_phase3_data.py'],
                  [sys.executable,'verification/check_formal3.py'],
                  [sys.executable,'-m','verification.hypothesis_checks'],
                  [sys.executable,'experiments/phase3_restart_demo.py','--output',str(tmp/'restart.json')]]
        for cmd in commands:
            t=time.perf_counter();r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=180)
            if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
            checks.append({'command':cmd[1:],'wall_seconds':time.perf_counter()-t,'result':json.loads(r.stdout) if r.stdout.strip() else {'unittest_output':r.stderr.strip()}})
        old=json.loads((tmp/'old.json').read_text());restart=json.loads((tmp/'restart.json').read_text())
    files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts and p.resolve()!=a.output.resolve() and p.suffix in {'.py','.md','.json','.jsonl','.csv','.gz','.lean','.cff','.yml','.txt','.js','.cjs','.html','.css','.png'})
    result={'status':'PASS','assessment':'implementation-owner self-verification; independent audit required','executed_at_utc':datetime.now(timezone.utc).isoformat(),
            'phase2_audited_sha':'af2ab36af92ceed297762ea98f9c4294629a85b2','phase2_merge':'22b752d377c88d158a4f67c0535f92e3f770f4de',
            'head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            'data_implementation_sha':json.loads((ROOT/'datasets/phase-3/manifest.json').read_text())['implementation_sha'],
            'environment':{'python':platform.python_version(),'platform':platform.platform()},'legacy_stages':14,'new_stages':5,'checks':checks,
            'legacy_results':old,'restart_demo':restart,'input_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'PASS','legacy_stages':14,'new_stages':5,'data_rows':checks[2]['result']['rows'],'hashed_inputs':len(files)}))
