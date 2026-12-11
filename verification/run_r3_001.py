"""Retain the 43-stage regression and add seven R3 result checks."""
import argparse,json,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--cff-schema',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--r4-report',type=Path);a=ap.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();checks=[]
 with tempfile.TemporaryDirectory() as td:
  previous=a.r4_report or Path(td)/'r4.json'
  if not a.r4_report:subprocess.run([sys.executable,'verification/run_r4_001.py','--cff-schema',str(a.cff_schema),'--output',str(previous)],cwd=ROOT,check=True,capture_output=True,text=True,timeout=300)
  legacy=json.loads(previous.read_text());assert legacy['head_sha']==head and legacy['status']=='PASS' and legacy['legacy_stages']==39 and legacy['r4_stages']==4
  commands=[[sys.executable,'verification/r3_001_checker.py','--data','datasets/r3-001'],[sys.executable,'-m','unittest','verification.test_r3_001','-v'],['node','verification/test_r3_001.cjs'],[sys.executable,'-m','verification.r3_001_assets'],[sys.executable,'-m','unittest','verification.test_r3_response','-v'],['node','verification/test_r3_response.cjs'],[sys.executable,'-m','verification.r3_response_preservation']]
  for cmd in commands:
   start=time.perf_counter();r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=180)
   if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
   checks.append({'command':cmd[1:],'wall_seconds':time.perf_counter()-start,'result':json.loads(r.stdout) if r.stdout.strip() else {'unittest_output':r.stderr.strip()}})
 result={'status':'PASS','assessment':'implementation-owner self-verification, independent review pending','head_sha':head,'tree':subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=ROOT,text=True).strip(),'legacy_stages':43,'added_stages':7,'checks':checks,'legacy':legacy}
 a.output.parent.mkdir(exist_ok=True,parents=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','stages':50,'head_sha':head}))
