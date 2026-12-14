"""Cross-check saved arithmetic and browser exports."""
import gzip,json
from pathlib import Path
from verification.check_r3_002_evidence import check as original_check
ROOT=Path(__file__).resolve().parents[1]
def consistent(report,browser):
 assert report['status']=='PASS'
 arithmetic=report['checks'][0]['result'];assert arithmetic['status']=='PASS' and arithmetic['total_rows']==35088 and arithmetic['profiles']==873 and arithmetic['main_families']==420 and arithmetic['scout_families']==450 and arithmetic['control_families']==3
 browser_rows=sum(v['rows'] for v in browser['views']);assert browser['status']=='PASS' and browser['total_exported_rows']==browser_rows==620
 assert len(browser['views'])==10 and len({v['id'] for v in browser['views']})==10
 assert all(v['rows']==v['drawn'] and v['export_exact'] and v['restore'] and v['profile_subject'] for v in browser['views'])
 assert len(browser['mutations'])==12 and len({v['id'] for v in browser['mutations']})==12
 assert all(v['hashes_rebound'] and v['cleared'] and v['direct_save_calls']==0 for v in browser['mutations'])
 return {'status':'PASS','scope':'saved arithmetic and export counts, not mathematical recomputation'}
def check():
 original=original_check();E=ROOT/'verification/evidence/r3-002';r=json.loads(gzip.decompress((E/'self-verification.json.gz').read_bytes()));b=json.loads(gzip.decompress((E/'browser.json.gz').read_bytes()));return {**consistent(r,b),'original_evidence_check':original}
if __name__=='__main__':print(json.dumps(check()))
