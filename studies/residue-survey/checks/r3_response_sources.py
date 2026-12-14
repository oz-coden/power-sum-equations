"""Preserve original execution-source bindings and require explicit validator successors."""
import hashlib,json,subprocess
from pathlib import Path
ALLOWED={'analysis/r3-001-contracts.js','analysis/r3-001-bootstrap.js','verification/browser_r3_001.py','research/r3-001/result-registry.json'}
def digest(b):return hashlib.sha256(b).hexdigest()
def check_current(root,path,old):
 current=(root/path).read_bytes()
 if current==old:return
 receipt=json.loads((root/'research/r3-001/validator-amendment.json').read_text())
 if receipt['schema_version']!='r3-001-validator-amendment-1' or receipt['audited_head']!='10bbcd933c3727a399db7c33afb7e8b8b237914e' or set(receipt['sources'])!=ALLOWED or path not in ALLOWED:raise ValueError('unapproved R3 successor')
 for p,binding in receipt['sources'].items():
  original=subprocess.check_output(['git','show',receipt['audited_head']+':'+p],cwd=root);new=(root/p).read_bytes()
  if digest(original)!=binding['original_sha256'] or digest(new)!=binding['successor_sha256']:raise ValueError('R3 successor bytes')
  if subprocess.check_output(['git','show',receipt['validation_source_sha']+':'+p],cwd=root)!=new:raise ValueError('R3 successor source commit')
