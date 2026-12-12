"""Six additive R3-003 stages; retain the independent legacy workflow unchanged."""
import argparse,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--legacy-report',type=Path);a=ap.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();commands=[[sys.executable,'verification/r3_003_checker.py','--data','datasets/r3-003'],[sys.executable,'-m','verification.r3_003_research'],[sys.executable,'-m','unittest','verification.test_r3_003','-v'],[sys.executable,'-m','verification.r3_003_preservation'],[sys.executable,'-m','verification.r3_002_evidence_consistency'],[sys.executable,'research/r3-003/reproduce_counterexample.py']];checks=[]
 for cmd in commands:
  t=time.monotonic();r=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True,timeout=120)
  if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
  checks.append({'command':cmd[1:],'seconds':time.monotonic()-t,'result':json.loads(r.stdout) if r.stdout.strip() else {'unittest_output':r.stderr}})
 legacy=None
 if a.legacy_report:
  legacy=json.loads(a.legacy_report.read_text());assert legacy['status']=='PASS' and legacy['head_sha']==head and legacy['legacy_stages']==50 and legacy['added_stages']==5
 report={'status':'PASS','assessment':'implementation-owner self-verification, not independent audit','head_sha':head,'tree':subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=ROOT,text=True).strip(),'legacy_stages':55,'added_stages':6,'legacy_same_head_executed':legacy is not None,'checks':checks,'legacy':legacy,'scope':'CI also runs the byte-unchanged legacy55-stage and browser workflow on the same HEAD'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','new_stages':6,'legacy_same_head_executed':legacy is not None,'head_sha':head}))
