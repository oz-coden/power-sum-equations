#!/usr/bin/env python3
"""Preserved 34-stage regression plus bounded Phase 5 integration checks."""
import argparse,json,os,platform,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--cff-schema',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args();checks=[]
 with tempfile.TemporaryDirectory() as temp:
  previous=Path(temp)/'phase4.json'
  commands=[[sys.executable,'verification/run_phase4.py','--cff-schema',str(a.cff_schema),'--output',str(previous)],[sys.executable,'-m','verification.phase5_inventory','--check'],[sys.executable,'-m','verification.check_phase5'],[sys.executable,'-m','unittest','verification.test_phase5','-v'],[sys.executable,'research/notes/power-residue-recurrence/minimal_counterexample.py'],[sys.executable,'research/notes/power-residue-recurrence/verify_finite.py']]
  for cmd in commands:
   start=time.perf_counter();r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=240)
   if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
   checks.append({'command':cmd[1:],'wall_seconds':time.perf_counter()-start,'result':json.loads(r.stdout) if r.stdout.strip() else {'unittest_output':r.stderr.strip()}})
  legacy=json.loads(previous.read_text())
 result={'status':'PASS','assessment':'implementation-owner self-verification, not independent audit','head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'phase4_accepted_merge':'77db92199a51b4156f501c6079980a1bf95c5be6','phase4_audited_sha':'30ebafa263148de6d1ba7dfdc0aa6a88b6f8aaec','phase4_audited_tree':'c43a476cb0da41b892141b7e93766eb5b1ce6ac6','legacy_stages':34,'added_stages':5,'checks':checks,'legacy':legacy,'environment':{'python':platform.python_version(),'platform':platform.platform()},'limitations':'No human peer review, general formalization of T412, novelty verification or large-search authorization is implied.'}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','legacy_stages':34,'added_stages':5}))
