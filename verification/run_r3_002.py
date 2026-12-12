"""Retain R3-001's 50 checks and add five bounded R3-002 checks."""
import argparse,json,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--cff-schema',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--r3-report',type=Path);a=ap.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();checks=[]
 with tempfile.TemporaryDirectory() as td:
  previous=a.r3_report or Path(td)/'r3.json'
  if a.r3_report is None:subprocess.run([sys.executable,'verification/run_r3_001.py','--cff-schema',str(a.cff_schema),'--output',str(previous)],cwd=ROOT,check=True,capture_output=True,text=True,timeout=300)
  legacy=json.loads(previous.read_text());assert legacy['status']=='PASS' and legacy['head_sha']==head and legacy['legacy_stages']==43 and legacy['added_stages']==7
  commands=[[sys.executable,'verification/r3_002_checker.py','--data','datasets/r3-002'],[sys.executable,'-m','verification.r3_002_research'],[sys.executable,'-m','unittest','verification.test_r3_002','-v'],['node','verification/test_r3_002.cjs'],[sys.executable,'-m','verification.r3_002_preservation']]
  for cmd in commands:
   start=time.perf_counter();r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=90)
   if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
   checks.append({'command':cmd[1:],'wall_seconds':time.perf_counter()-start,'result':json.loads(r.stdout) if r.stdout.strip() else {'unittest_output':r.stderr.strip()}})
 result={'status':'PASS','assessment':'implementation-owner checks, not independent audit','head_sha':head,'tree':subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=ROOT,text=True).strip(),'legacy_stages':50,'added_stages':5,'checks':checks,'legacy':legacy};a.output.parent.mkdir(exist_ok=True,parents=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','stages':55,'head_sha':head}))
