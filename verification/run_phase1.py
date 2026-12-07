#!/usr/bin/env python3
"""Run bounded checks, preserving the archived Phase 0 verification report."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
ACCEPTED='684da2f2a9bcccf39b86fa30742389abbb22d5bb'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cff-schema',type=Path,required=True)
    parser.add_argument('--output',type=Path,default=ROOT/'verification/phase1-report.json')
    args=parser.parse_args()
    checks=[]
    commands=[[sys.executable,'verification/'+name] for name in
              ['verify.py','independent_check.py','check_foundations.py','check_definitions.py','check_repository.py','resource_estimates.py']]
    commands += [[sys.executable,'-m','unittest','verification.test_phase1','-v'],
                 [sys.executable,'verification/check_phase1_artifacts.py','--cff-schema',str(args.cff_schema)],
                 [sys.executable,'verification/check_formal.py'],[sys.executable,'verification/check_smt.py']]
    for command in commands:
        start=time.monotonic()
        run=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=120)
        if run.returncode:
            print(run.stdout, file=sys.stderr)
            print(run.stderr, file=sys.stderr)
            run.check_returncode()
        result=json.loads(run.stdout) if run.stdout.strip() else {'status':'PASS','unittest_output':run.stderr.strip()}
        checks.append({'command':command[1:] if '--cff-schema' not in command else command[1:3]+['PINNED_OFFICIAL_CFF_1.2.0_SCHEMA'],
                       'wall_seconds':round(time.monotonic()-start,6),'result':result})
    # The curated identities and the complete accepted Phase 0 files are immutable snapshots.
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only',ACCEPTED,'research/phase-0','datasets/known-solutions.csv'],cwd=ROOT,text=True).splitlines()
    for path in paths:
        before=subprocess.check_output(['git','show',ACCEPTED+':'+path],cwd=ROOT)
        if (ROOT/path).read_bytes()!=before:raise RuntimeError('Accepted Phase 0 input changed: '+path)
    for path in ['research/references/references.csv','research/references/claims.csv']:
        before=subprocess.check_output(['git','show',ACCEPTED+':'+path],cwd=ROOT)
        if not (ROOT/path).read_bytes().startswith(before):raise RuntimeError('Old ledger rows rewritten')
    suffixes={'.md','.csv','.py','.json','.lean','.cff','.yml','.txt'}
    files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts
                 and p.suffix in suffixes and p.resolve()!=args.output.resolve())
    report={'status':'PASS','scope':'author-side bounded self-verification; not independent audit',
            'executed_at_utc':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'platform':platform.platform(),
            'accepted_phase0_merge':ACCEPTED,'phase0_unchanged_files':len(paths),'old_ledger_rows_preserved':True,
            'experiment_implementation_commit':json.loads((ROOT/'datasets/phase-1/comparison.json').read_text())['implementation_commit'],
            'checks':checks,'input_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'PASS','checks':len(checks),'phase0_unchanged_files':len(paths),'hashed_inputs':len(files)}))


if __name__=='__main__':main()
