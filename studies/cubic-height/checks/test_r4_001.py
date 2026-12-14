"""Independent finite-set and adversarial sparse-guarantee regressions."""
import copy,json,tempfile,subprocess,sys,unittest
from pathlib import Path
from .r4_001_checker import ROOT,check,semantic,full_box

class R4001(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  load=lambda p:json.loads((ROOT/p).read_text());cls.f=load('datasets/r4-001/finite-verification.json');cls.l=load('datasets/r4-001/boundary-overlay.json');cls.parent=load('datasets/phase-4/boundary-guarantees.json');cls.spec=load('experiments/r4_001-spec.json')
 def test_formal_bound_artifacts(self):self.assertEqual(check()['minimum_height'],34)
 def test_unrestricted_boxes(self):
  self.assertEqual(full_box(33)[0],[]);s,work=full_box(34);self.assertEqual(len(s),6);self.assertEqual({tuple(sorted(z[1:])) for z in s},{(14,23,29)});self.assertLess(work,10000)
 def test_oracle_rejects_invalid_height(self):
  for h in [True,-1,35,34.0,'34',None]:
   with self.assertRaises(ValueError):full_box(h)
 def test_empty_box_and_no_pruning_assumption(self):self.assertEqual(full_box(0)[0],[])
 def test_standalone_oracle_without_project(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'oracle.py';p.write_bytes((ROOT/'verification/r4_001_oracle.py').read_bytes());r=subprocess.run([sys.executable,'-I','-S',str(p)],cwd=t,capture_output=True,text=True,check=True,timeout=10);d=json.loads(r.stdout);self.assertEqual([len(v['ordered_solutions']) for v in d['boxes']],[0,6])
 def test_all_orderings_preserved_and_swap(self):
  for x,y in self.f['solutions']['exchanged_ordered_solutions']:
   self.assertEqual(sum(int(v)*int(v)*int(v) for v in x)-sum(int(v)*int(v)*int(v) for v in y),-4)
  a=self.f['solutions']['ordered_solutions'];self.assertEqual(len({json.dumps(w) for w in a}),6);self.assertEqual(self.f['solutions']['exchanged_ordered_solutions'],[w[::-1] for w in a])
 def test_predicate_values_and_quotient(self):
  p=self.f['provided_input'];self.assertEqual(p['properties'],{'gcd':1,'primitive':True,'nontrivial':True,'cancellation_reduced':True,'indecomposable':True,'height':34,'nonzero':True});self.assertEqual(p['side'],[['34'],['14','23','29']]);self.assertEqual(p['storage'],p['side'])
 def test_historical_bytes_and_sparse_node_count(self):
  r=subprocess.check_output(['git','show','fa4e51b79da447eb97d8fad71ff698766feed0bb:datasets/phase-4/boundary-guarantees.json'],cwd=ROOT);self.assertEqual((ROOT/'datasets/phase-4/boundary-guarantees.json').read_bytes(),r);self.assertEqual(self.l['history']['total_nodes'],1726)
 def test_existing_solver_covers_all_representatives(self):self.assertEqual(self.f['paths']['existing_engine']['point_boxes'],1001);self.assertEqual(self.f['paths']['existing_engine']['examined'],1001)
 def test_global_count_not_six(self):self.assertIsNone(self.f['guarantees']['global_ordered_count_upper']);self.assertIsNone(self.f['solutions']['global_total_count'])
 def test_preservation_guard_rejects_old_asset_mutations(self):
  import shutil
  from .check_r4_001_preservation import check as preserve
  with tempfile.TemporaryDirectory() as temp:
   target=Path(temp)/'repo';shutil.copytree(ROOT,target,ignore=shutil.ignore_patterns('.git','__pycache__'));(target/'.git').symlink_to(ROOT/'.git')
   self.assertEqual(preserve(target)['status'],'PASS')
   for name in ['research/theory/phase4-recurrence-supplement.md','datasets/phase-4/manifest.json']:
    file=target/name;before=file.read_bytes();file.write_bytes(before+b' ')
    with self.assertRaises(ValueError):preserve(target)
    file.write_bytes(before)
 def test_semantic_mutations_are_rejected(self):
  def mutations(f,l):
   return {
    'negative witness':lambda:l['updates'][0]['witness'][1].__setitem__(0,'-14'),
    'numeric witness':lambda:l['updates'][0]['witness'][0].__setitem__(0,34),
    'boolean Subject':lambda:l['updates'][0]['subject']['equation'].__setitem__('p',True),
    'positive domain':lambda:l['updates'][0]['subject'].__setitem__('domain','positive'),
    'new primitive restriction':lambda:l['updates'][0]['subject']['filters'].__setitem__('primitive',True),
    'finite Subject':lambda:l['updates'][0]['subject'].__setitem__('height','34'),
    'wrong constant':lambda:l['updates'][0]['subject']['equation'].__setitem__('c','-4'),
    'missing ordering':lambda:f['solutions']['ordered_solutions'].pop(),
    'inconsistent solution height':lambda:f['solutions'].__setitem__('height','33'),
    'duplicate ordering':lambda:f['solutions']['ordered_solutions'].__setitem__(1,f['solutions']['ordered_solutions'][0]),
    'false H33 guarantee':lambda:f['guarantees'].__setitem__('ordered_count_H33','1'),
    'false minimum':lambda:f['guarantees'].__setitem__('global_minimum_height','33'),
    'global exact six':lambda:l['updates'][0]['global_count'].__setitem__('upper','6'),
    'incomplete oracle':lambda:f['paths']['unrestricted_pair_oracle'][1].__setitem__('complete',False),
    'incomplete solver':lambda:f['paths']['existing_engine'].__setitem__('complete',False),
    'parent history':lambda:l['updates'][0].__setitem__('parent_id','wrong'),
    'missing update':lambda:l['updates'].pop(),
    'unrelated target':lambda:l['updates'][1].__setitem__('record_id','P4-finite-boundaries-000000'),
    'false swap':lambda:l['updates'][1]['transformation'].__setitem__('source_node','R4-001:provided'),
    'false permutation':lambda:l['updates'][0]['transformation'].__setitem__('negative_indices',[0,1,2]),
    'unknown proof':lambda:l['updates'][0].__setitem__('proof_ids',['T999']),
    'provided root changed':lambda:l['roots'][0].__setitem__('witness',[['34'],['14','23','29']]),
    'finite bound omitted':lambda:l['roots'][1]['subject'].__setitem__('height',None),
    'false node accounting':lambda:l['history'].__setitem__('total_history_nodes',2288),
    'wrong current count':lambda:l['counts']['r4-001'].__setitem__('yes',250),
    'boolean count':lambda:l['counts']['r4-001'].__setitem__('unknown',False),
    'preview':lambda:l.__setitem__('preview',True)}
  for name in mutations(copy.deepcopy(self.f),copy.deepcopy(self.l)):
   with self.subTest(name=name):
    f,l=copy.deepcopy(self.f),copy.deepcopy(self.l);mutations(f,l)[name]()
    with self.assertRaises(ValueError):semantic(f,l,self.parent,self.spec)

if __name__=='__main__':unittest.main()
