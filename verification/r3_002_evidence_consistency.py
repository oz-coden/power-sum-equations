"""Additive evidence-summary checks; old artifacts/checker remain byte-identical.

This is a structural crosscheck, not a substitute for arithmetic or UI validation.
"""
import gzip,json
from pathlib import Path
from verification.check_r3_002_evidence import check as original_check
ROOT=Path(__file__).resolve().parents[1]
def consistent(report,browser):
 # Named schemas, not a guessed recursive rule: historical reports have
 # different count conventions (e.g. Phase5 has an additional policy check).
 current=report
 for legacy,added in [(50,5),(43,7)]:
  assert current['status']=='PASS' and (current['legacy_stages'],current['added_stages'])==(legacy,added)
  assert len(current['checks'])==added
  for c in current['checks']:
   assert c['wall_seconds']>=0 and 'result'in c
   if 'status'in c['result']:assert c['result']['status']=='PASS'
  current=current['legacy']
 assert current['status']=='PASS' and current['legacy_stages']==39 and current['r4_stages']==4 and len(current['checks'])==4
 arithmetic=report['checks'][0]['result'];assert arithmetic['status']=='PASS' and arithmetic['total_rows']==35088 and arithmetic['profiles']==873 and arithmetic['main_families']==420 and arithmetic['scout_families']==450 and arithmetic['control_families']==3
 browser_rows=sum(v['rows'] for v in browser['views']);assert browser['status']=='PASS' and browser['total_exported_rows']==browser_rows==620
 assert len(browser['views'])==10 and len({v['id'] for v in browser['views']})==10
 assert all(v['rows']==v['drawn'] and v['export_exact'] and v['restore'] and v['profile_subject'] for v in browser['views'])
 assert len(browser['mutations'])==12 and len({v['id'] for v in browser['mutations']})==12
 assert all(v['hashes_rebound'] and v['cleared'] and v['direct_save_calls']==0 for v in browser['mutations'])
 return {'status':'PASS','scope':'named saved-report counts and nested success, not mathematical recomputation'}
def check():
 original=original_check();E=ROOT/'verification/evidence/r3-002';r=json.loads(gzip.decompress((E/'self-verification.json.gz').read_bytes()));b=json.loads(gzip.decompress((E/'browser.json.gz').read_bytes()));return {**consistent(r,b),'original_evidence_check':original}
if __name__=='__main__':print(json.dumps(check()))
