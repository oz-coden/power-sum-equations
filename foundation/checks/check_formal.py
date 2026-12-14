#!/usr/bin/env python3
"""Compile component lemmas with the pinned Lean kernel and inspect axiom output."""
import json
import os
import re
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'formal/PowerSum.lean'
text=source.read_text()
if re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',text):
    raise RuntimeError('Unapproved proof escape in Lean source')
lean=os.environ.get('POWERSUM_LEAN','lean')
version=subprocess.check_output([lean,'--version'],text=True).strip()
if not re.search(r'version 4\.19\.0\b',version):
    raise RuntimeError('Pinned Lean 4.19.0 required')
result=subprocess.run([lean,str(source)],capture_output=True,text=True,timeout=60,check=True)
if 'sorryAx' in result.stdout+result.stderr or result.stderr.strip():
    raise RuntimeError('Unexpected diagnostic or omitted proof')
lines=result.stdout.strip().splitlines()
if not lines or len(lines)!=len(re.findall(r"(?m)^ *#print axioms ", source.read_text())):
    raise RuntimeError('Missing axiom report')
allowed={'propext','Classical.choice','Quot.sound'}
for line in lines:
    if 'depends on axioms:' in line:
        dependencies=set(line.split('[',1)[1].rstrip(']').split(', '))
        if not dependencies <= allowed:
            raise RuntimeError('Unapproved custom axiom')
    elif 'does not depend on any axioms' not in line:
        raise RuntimeError('Unexpected axiom report')
print(json.dumps({'status':'PASS','lean':version,'theorems':len(lines),'axiom_reports':lines,
                  'scope':'component lemmas only; no formal proof of Python implementation'}))
