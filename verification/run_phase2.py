#!/usr/bin/env python3
"""Combined author-side check, preserving accepted Phase 0/1 snapshots."""
import argparse,hashlib,json,os,platform,subprocess,sys,tempfile,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ACCEPTED='06bc12be7d831407ac596cb29105a5da8bacf02a'


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--cff-schema',type=Path,required=True);ap.add_argument('--output',type=Path,default=ROOT/'verification/phase2-report.json');args=ap.parse_args()
    checks=[]
    with tempfile.TemporaryDirectory(prefix='powersum-phase2-validation-') as scratch:
        legacy=Path(scratch)/'phase1-rerun.json'
        commands=[[sys.executable,'verification/run_phase1.py','--cff-schema',str(args.cff_schema),'--output',str(legacy)],
                  [sys.executable,'-m','unittest','verification.test_phase2','verification.test_phase2_remediation','verification.test_dependency_remediation','-v'],
                  [sys.executable,'-m','verification.check_phase2_artifacts'],[sys.executable,'verification/check_formal2.py'],
                  [sys.executable,'verification/reproduce_phase2_findings.py','--expect-fixed']]
        for cmd in commands:
            start=time.monotonic();r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=180)
            if r.returncode:
                print(r.stdout,file=sys.stderr);print(r.stderr,file=sys.stderr);r.check_returncode()
            result=json.loads(r.stdout) if r.stdout.strip() else {'status':'PASS','unittest_output':r.stderr.strip()}
            checks.append({'command':cmd[1:3] if '--cff-schema' in cmd else cmd[1:],'wall_seconds':round(time.monotonic()-start,6),'result':result})
        old=json.loads(legacy.read_text())
    protected=subprocess.check_output(['git','ls-tree','-r','--name-only',ACCEPTED,'research/phase-0','research/phase-1','datasets/known-solutions.csv','datasets/phase-1','formal/PowerSum.lean','research/theory/elementary-propositions.md','research/theory/phase1-propositions.md','verification/latest-report.json','verification/phase1-report.json','verification/audit-response-checks.json'],cwd=ROOT,text=True).splitlines()
    for path in protected:
        original=subprocess.check_output(['git','show',ACCEPTED+':'+path],cwd=ROOT)
        if (ROOT/path).read_bytes()!=original:raise RuntimeError('Accepted snapshot altered: '+path)
    for path in ['research/references/claims.csv','research/references/references.csv']:
        original=subprocess.check_output(['git','show',ACCEPTED+':'+path],cwd=ROOT)
        if not (ROOT/path).read_bytes().startswith(original):raise RuntimeError('Accepted ledger prefix altered')
    metadata=json.loads((ROOT/'datasets/phase-2/metadata.json').read_text())
    suffixes={'.md','.csv','.py','.json','.lean','.cff','.yml','.txt'}
    inputs=sorted(p for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts and p.suffix in suffixes and p.resolve()!=args.output.resolve())
    report={'status':'PASS','scope':'author-side validation for independent Phase2 audit; not independent audit or unknown-region search',
            'executed_at_utc':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'platform':platform.platform(),
            'phase1_audited_sha':'261f1f2df0d2824c0804e128b967fc75ef045360','phase1_merge':ACCEPTED,
            'implementation_commit':metadata['implementation_commit'],'protected_snapshot_files':len(protected),'old_ledger_rows_preserved':True,
            'legacy_command_groups':len(old['checks']),'additional_command_groups':len(checks)-1,'checks':checks,'legacy_results':old['checks'],
            'input_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}}
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'PASS','legacy_command_groups':len(old['checks']),'additional_command_groups':len(checks)-1,'protected_snapshot_files':len(protected),'hashed_inputs':len(inputs)}))


if __name__=='__main__':main()
