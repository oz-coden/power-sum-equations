"""Bind historical generation sources and the narrowly scoped R4-L01 validator successor."""
import hashlib,json,subprocess
PATHS={'analysis/r4-001-contracts.js','analysis/r4-001-app.js','verification/r4_001_checker.py'}
def digest(b):return hashlib.sha256(b).hexdigest()
def check_source(root,manifest,path,expected):
 old=subprocess.check_output(['git','show',manifest['implementation_sha']+':'+path],cwd=root)
 if digest(old)!=expected:raise ValueError('historical generation source hash')
 raw=(root/path).read_bytes()
 if raw==old:return
 receipt=json.loads((root/'research/r3-001/r4-l01-amendment.json').read_text())
 if receipt['schema_version']!='r4-l01-validator-amendment-1' or receipt['original_generation_sha']!=manifest['implementation_sha'] or receipt['original_input_hash']!=manifest['input_hash'] or set(receipt['sources'])!=PATHS or path not in PATHS:raise ValueError('unapproved historical source amendment')
 for p,e in receipt['sources'].items():
  original=subprocess.check_output(['git','show',manifest['implementation_sha']+':'+p],cwd=root);current=(root/p).read_bytes()
  if e['original_sha256']!=digest(original) or (root/e['original_snapshot']).read_bytes()!=original or digest(current)!=e['amended_sha256']:raise ValueError('amended source bytes')
  if subprocess.check_output(['git','show',receipt['validation_source_sha']+':'+p],cwd=root)!=current:raise ValueError('amended validation revision')
