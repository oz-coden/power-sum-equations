"""Limited known R4 nested-state check; no historical evidence is rewritten."""
import gzip,json
from pathlib import Path
from verification.r3_002_evidence_consistency import check as earlier
ROOT=Path(__file__).resolve().parents[1]
def deep_r4(report):
 r4=report['legacy']['legacy'];assert r4['status']=='PASS' and r4['r4_stages']==4 and len(r4['checks'])==4
 checked=0
 for c in r4['checks']:
  if 'status'in c['result']:assert c['result']['status']=='PASS';checked+=1
 assert checked>=1
 return {'status':'PASS','known_R4_result_states':checked,'scope':'named R4 report schema only; not arbitrary-depth JSON or mathematical recomputation'}
def check():
 previous=earlier();report=json.loads(gzip.decompress((ROOT/'verification/evidence/r3-002/self-verification.json.gz').read_bytes()));return{**deep_r4(report),'earlier_evidence':previous}
if __name__=='__main__':print(json.dumps(check()))
