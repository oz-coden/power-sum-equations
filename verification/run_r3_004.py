"""Seven bounded additive checks; legacy 61 stages remain in their own workflows."""
import argparse,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();checks=[]
 commands=[[sys.executable,'verification/r3_004_checker.py','--data','datasets/r3-004'],[sys.executable,'-m','verification.r3_004_research'],[sys.executable,'-m','unittest','verification.test_r3_004','-v'],['node','verification/test_r3_004.cjs'],[sys.executable,'-m','verification.r3_004_preservation'],[sys.executable,'-m','verification.r3_004_evidence_consistency'],[sys.executable,'research/r3-004/reproduce.py']]
 for cmd in commands:
  t=time.monotonic();r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=120)
  if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
  lines=r.stdout.strip().splitlines();result=(json.loads(lines[0]) if len(lines)==1 else {'examples':[json.loads(l) for l in lines]}) if lines else {'unittest_output':r.stderr}
  checks.append({'command':cmd[1:],'seconds':time.monotonic()-t,'result':result})
 report={'status':'PASS','assessment':'implementation-owner self-verification, not independent audit','head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'tree':subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=ROOT,text=True).strip(),'legacy_stages':61,'added_stages':7,'checks':checks,'scope':'legacy55+6 workflows and actual-browser jobs run separately on the same HEAD; formal experiment receipt is separate'}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','new_stages':7,'head_sha':report['head_sha']}))
