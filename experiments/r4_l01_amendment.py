"""Record the committed validator amendment without rewriting R4 mathematics."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 m=json.loads((ROOT/'datasets/r4-001/manifest.json').read_text());head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();sources={}
 for p in ['analysis/r4-001-contracts.js','analysis/r4-001-app.js','verification/r4_001_checker.py']:
  old=subprocess.check_output(['git','show',m['implementation_sha']+':'+p],cwd=ROOT);current=(ROOT/p).read_bytes();snap='research/r3-001/r4-l01-original/'+Path(p).name
  assert (ROOT/snap).read_bytes()==old and subprocess.check_output(['git','show',head+':'+p],cwd=ROOT)==current
  sources[p]={'original_sha256':hashlib.sha256(old).hexdigest(),'amended_sha256':hashlib.sha256(current).hexdigest(),'original_snapshot':snap}
 r={'schema_version':'r4-l01-validator-amendment-1','original_generation_sha':m['implementation_sha'],'original_input_hash':m['input_hash'],'audited_r4_sha':'bb637bacf7e61760a91ca6f3699fccd3ef93f315','audited_r4_tree':'02753e15abc07a4c25a76518a917acd50bda426a','accepted_r4_sha':'a9af8652f05c83cfdb0f2adc6d067745c44ef304','validation_source_sha':head,'sources':sources,'mathematical_data_changed':False,'change':'Require the redundant solution height to equal Subject.height; preserve historical generation provenance and bind the current validator separately.'}
 (ROOT/'research/r3-001/r4-l01-amendment.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'status':'PASS','validation_source_sha':head,'mathematical_data_changed':False}))
if __name__=='__main__':main()
