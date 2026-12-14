"""Exercise saved views and the recurrence hypotheses."""
from pathlib import Path
import copy,json,unittest
from .check_phase5 import check_presets,check_contract,ROOT

class Phase5(unittest.TestCase):
 def test_stale_preset_and_unknown_field_refused(self):
  views=json.loads((ROOT/'research/phase-5/view-presets.json').read_text())['presets'];cat=json.loads((ROOT/'research/phase-5/dataset-catalogue.json').read_text())['datasets']
  for kind in ['hash','field','type','link']:
   v=copy.deepcopy(views)
   if kind=='hash':v[0]['view']['provenance']['dataset_sha256']='0'*64
   elif kind=='field':v[0]['view']['x']='invented_field'
   elif kind=='type':v[0]['phase']=True
   else:v[0]['url']+='bad'
   with self.assertRaises((ValueError,TypeError)):check_presets(v,cat)
 def test_bilingual_scope_and_formula_mutations(self):
  n=ROOT/'research/notes/power-residue-recurrence';texts=[(n/f'note.{l}.md').read_text() for l in ['en','ja']];c=json.loads((n/'theorem-contract.json').read_text());check_contract(texts,c)
  bad=copy.deepcopy(c);bad['degree_zero_included']=True
  with self.assertRaises(ValueError):check_contract(texts,bad)
  badtext=texts[1].replace('D_e:=I_e-pI_{e-1}','D_e:=I_e+pI_{e-1}')
  with self.assertRaises(ValueError):check_contract([texts[0],badtext],c)
 def test_independent_finite_path_in_empty_directory(self):
  import subprocess,tempfile,sys
  n=ROOT/'research/notes/power-residue-recurrence'
  with tempfile.TemporaryDirectory() as tmp:
   tmp=Path(tmp)
   for filename in ['minimal_counterexample.py','verify_finite.py']:
    (tmp/filename).write_bytes((n/filename).read_bytes());r=subprocess.run([sys.executable,filename],cwd=tmp,capture_output=True,text=True,check=True,timeout=10);d=json.loads(r.stdout)
    if filename.startswith('minimal'):self.assertEqual((d['left'],d['right']),(3,4))
    else:self.assertEqual(d['exceptions'],[[2,2,3,-1]])
if __name__=='__main__':unittest.main()
