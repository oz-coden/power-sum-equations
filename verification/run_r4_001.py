#!/usr/bin/env python3
"""Retain Phase5's 39 checks and add four R4-001 checks; reuse only same-head CI output."""
import argparse,json,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--cff-schema',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--phase5-report',type=Path,help='Already executed Phase5 report from an earlier CI step at this exact HEAD; not proof of execution by itself');a=ap.parse_args();checks=[];head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 with tempfile.TemporaryDirectory() as t:
  previous=a.phase5_report or Path(t)/'phase5.json'
  if a.phase5_report is None:
   r=subprocess.run([sys.executable,'verification/run_phase5.py','--cff-schema',str(a.cff_schema),'--output',str(previous)],cwd=ROOT,capture_output=True,text=True,timeout=300)
   if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
  legacy=json.loads(previous.read_text())
  if legacy['status']!='PASS' or legacy['head_sha']!=head or legacy['legacy_stages']!=34 or legacy['added_stages']!=5:raise ValueError('Phase5 regression must pass at the same HEAD')
  commands=[[sys.executable,'-m','verification.r4_001_checker'],[sys.executable,'-m','unittest','verification.test_r4_001','-v'],['node','verification/test_r4_001.cjs'],[sys.executable,'-m','verification.check_r4_001_preservation']]
  for cmd in commands:
   start=time.perf_counter();r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=30)
   if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
   checks.append({'command':cmd[1:],'wall_seconds':time.perf_counter()-start,'result':json.loads(r.stdout) if r.stdout.strip() else {'unittest_output':r.stderr.strip()}})
 result={'status':'PASS','assessment':'implementation-owner self-verification, not independent audit','head_sha':head,'phase5_accepted_sha':'42aab7e7cfe986f59dc1e32bd7549e53e83c1fda','phase5_audited_sha':'fa4e51b79da447eb97d8fad71ff698766feed0bb','phase5_tree':'e29d48a7c10ac21a00a21346bf30f14af14a5fe9','legacy_stages':39,'r4_stages':4,'legacy_execution':'reused earlier CI step at identical HEAD' if a.phase5_report else 'executed in this runner','checks':checks,'legacy':legacy}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','legacy_stages':39,'r4_stages':4,'head_sha':head}))
