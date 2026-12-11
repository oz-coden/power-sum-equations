#!/usr/bin/env python3
"""Bounded author-side regression and independent Phase 4 data replays."""
import argparse,json,os,platform,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--cff-schema',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();checks=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);commands=[[sys.executable,'verification/run_phase3.py','--cff-schema',str(a.cff_schema),'--output',str(tmp/'phase3.json')],
            [sys.executable,'-m','unittest','verification.test_phase4','verification.test_phase4_remediation','-v'],[sys.executable,'verification/phase4_residue_checker.py'],
            [sys.executable,'-m','verification.phase4_research_checker'],[sys.executable,'-m','verification.phase4_dependencies'],
            [sys.executable,'verification/check_formal4.py'],['node','verification/test_phase4_analysis.cjs'],[sys.executable,'-m','verification.phase4_observations','--check'],[sys.executable,'-m','verification.boundary_followup4'],[sys.executable,'-m','verification.literature_boundary4'],[sys.executable,'-m','verification.phase4_hypothesis_checker'],[sys.executable,'-m','verification.boundary_guarantees4'],[sys.executable,'-m','verification.boundary_guarantees_checker'],['node','verification/test_boundary4.cjs'],[sys.executable,'-m','verification.recurrence_supplement4','--check'],[sys.executable,'-m','verification.check_phase4_remediation_assets']]
        for cmd in commands:
            t=time.perf_counter();r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=180)
            if r.returncode:print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
            checks.append({'command':cmd[1:],'wall_seconds':time.perf_counter()-t,'result':json.loads(r.stdout) if r.stdout.strip() else {'unittest_output':r.stderr.strip()}})
        legacy=json.loads((tmp/'phase3.json').read_text())
    result={'status':'PASS','assessment':'implementation-owner self-verification, not independent audit','head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'phase3_audited_sha':'bc356e18829324c8bf0efcb15b51ff0feebfaafc','phase3_merge':'86807274738f6c1a64dfbde16db1051931784b14',
        'data_implementation_sha':json.loads((ROOT/'datasets/phase-4/manifest.json').read_text())['implementation_sha'],'environment':{'python':platform.python_version(),'platform':platform.platform()},'checks':checks,'legacy':legacy,'phase4_stages':15,'performance':'generation timings retained in manifest; not regenerated or asserted as a speed threshold in CI'}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','legacy_stages':19,'phase4_stages':15,'rows':checks[3]['result']['rows']}))
