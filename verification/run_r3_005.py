"""Six bounded additive validation stages; old68 stages run in unchanged workflows."""
import argparse,json,pathlib,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[1]
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=pathlib.Path,required=True);a=ap.parse_args();checks=[]
 commands=[[sys.executable,'verification/r3_005_checker.py','--data','datasets/r3-005'],[sys.executable,'-m','verification.r3_005_research'],[sys.executable,'-m','unittest','verification.test_r3_005','verification.test_r3_005_m01','-v'],[sys.executable,'-m','verification.r3_005_preservation'],[sys.executable,'-m','verification.r3_005_exports'],[sys.executable,'research/r3-005/reproduce.py']]
 for cmd in commands:
  t=time.monotonic();r=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True,timeout=240)
  if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
  lines=r.stdout.strip().splitlines();result=(json.loads(lines[0]) if len(lines)==1 else {'examples':[json.loads(l) for l in lines]}) if lines else {'unittest_output':r.stderr};checks.append({'command':cmd[1:],'seconds':time.monotonic()-t,'result':result})
 report={'status':'PASS','head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'tree':subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=ROOT,text=True).strip(),'legacy_stages':68,'added_stages':6,'checks':checks,'assessment':'owner self-verification, not independent audit','scope':'numeric formal experiment has separate60sec limit; legacy workflows and browser tests separate'};a.output.parent.mkdir(exist_ok=True,parents=True);a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','new_stages':6,'head_sha':report['head_sha']}))
