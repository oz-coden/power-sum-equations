#!/usr/bin/env python3
"""Compile four finite-image lemmas and inspect foundational dependencies."""
import json,os,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'formal/Phase4.lean'
if re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',p.read_text()):raise RuntimeError('Proof escape in source')
lean=os.environ.get('POWERSUM_LEAN','lean')
version=subprocess.check_output([lean,'--version'],text=True).strip()
if not re.search(r'version 4\.19\.0\b',version):raise RuntimeError('Pinned Lean 4.19.0 required')
r=subprocess.run([lean,str(p)],text=True,capture_output=True,check=True,timeout=60)
lines=r.stdout.strip().splitlines()
if r.stderr.strip() or not lines or len(lines)!=len(re.findall(r"(?m)^ *#print axioms ", p.read_text())) or 'sorryAx' in r.stdout:raise RuntimeError('Incomplete component proofs')
for line in lines:
 if 'depends on axioms:' in line:
  used=set(line.split('[',1)[1].rstrip(']').split(', '))
  if not used<={'propext','Classical.choice','Quot.sound'}:raise RuntimeError('Custom axiom')
 elif 'does not depend on any axioms' not in line:raise RuntimeError('Unexpected diagnostic')
print(json.dumps({'status':'PASS','lean':version,'theorems':len(lines),'axiom_reports':lines,'scope':'component statements only; not a verified Python implementation or full cardinality/map proof'}))
