"""Limit M01 changes against the879-file independent-audit baseline."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
AUDITED = 'd918a07db4c0d24b21af5171935c895a95fb6c33'
ALLOWED_CHANGED = {
    'verification/check_r3_005_evidence.py',
    'verification/browser_r3_005.py',
    'verification/run_r3_005.py',
    '.github/workflows/r3-005.yml',
}


def check():
    records = subprocess.check_output(['git','ls-tree','-rz',AUDITED],cwd=ROOT).split(b'\0')
    receipts = [];changed = []
    for record in records:
        if not record:continue
        header, raw_path = record.split(b'\t');mode, kind, blob = header.decode().split();path = raw_path.decode()
        before = subprocess.check_output(['git','cat-file','blob',blob],cwd=ROOT)
        after = (ROOT/path).read_bytes()
        if before != after:
            if path not in ALLOWED_CHANGED:raise AssertionError('M01 changed protected path: '+path)
            changed.append(path)
        else:receipts.append({'path':path,'mode':mode,'blob':blob,'bytes':len(after),'sha256':hashlib.sha256(after).hexdigest()})
    assert len(receipts)+len(changed)==879 and set(changed)==ALLOWED_CHANGED
    return {'status':'PASS','audited_head':AUDITED,'baseline_files':879,'unchanged_files':len(receipts),'changed_files':sorted(changed),'old822_preserved_by_unchanged_prefix_baseline':True,'files':receipts}


if __name__ == '__main__':print(json.dumps(check()))
