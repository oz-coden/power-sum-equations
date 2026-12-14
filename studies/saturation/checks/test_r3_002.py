"""Contract, mathematical boundary and adversarial finite tests for R3-002."""
import json,tempfile,unittest
from pathlib import Path
from powersum.r3_additive import compute,members
from verification.r3_002_checker import family,verify,ROOT
from verification.r3_002_fixtures import KINDS,materialize
class R32Tests(unittest.TestCase):
    def test_integer_type_and_limits(self):
        for args in [(True,8,2),(2,True,2),(2,8,True),(65,8,2),(2,257,2),(2,8,11)]:
            with self.subTest(args=args),self.assertRaises(ValueError):compute(*args)
    def test_zero_degree_and_empty_sum(self):
        r=compute(0,8,10);self.assertIsNone(r['tau_plus']);self.assertEqual(members(r['table'][0,0],8),[0]);self.assertEqual(members(r['table'][2,3],8),[7]);self.assertEqual(members(r['R'],8),[1])
    def test_old_small_reference_path(self):
        for m,M in [(1,7),(2,8),(3,9),(4,16)]:
            a=compute(m,M,10);b=family(m,M,10);self.assertEqual(a['frontier'],b['frontier']);self.assertTrue(all(members(v,M)==sorted(b['table'][k]) for k,v in a['table'].items()))
    def test_square_counterexample(self):
        r=family(4,8,2);self.assertEqual(sorted(r['table'][2,0]),[0,1,2]);self.assertEqual(sorted(r['table'][1,1]),[0,1,7])
    def test_mixed_minimum_not_window_minimum(self):
        r=family(32,256,10);self.assertEqual((r['tau_plus'],r['tau_exists'],r['tau_all']),(128,127,128));self.assertTrue(all(len(S)<256 for S in r['table'].values()))
    def test_frontier_threshold_formulas(self):
        r=family(6,27,10);self.assertEqual(min(p+q for p,q in r['frontier']),8);self.assertEqual(max(p+q for p,q in r['frontier']),9)
    def test_prescribed_coverage_count(self):
        from verification.r3_002_checker import expected
        p=json.loads((ROOT/'research/r3-002/plan.json').read_text());scope=expected(p);self.assertEqual(len(scope),873);self.assertEqual(sum((K+1)*(K+2)//2+(kind=='main') for m,M,K,kind in scope),35088)
    def test_semantic_fixtures(self):
        for kind in KINDS:
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as td:
                target=Path(td)/'bad';materialize(target,kind)
                with self.assertRaises((ValueError,KeyError,TypeError)):verify(target)
    def test_zero_plus_single_coset_exception(self):
        self.assertEqual(family(4,16,10)['tau_plus'],15)
        r=family(6,16,10);self.assertEqual((r['tau_plus'],r['tau_exists'],r['tau_all']),(8,7,8))
    def test_nonunit_P06_extension(self):
        r=family(2,27,2);self.assertEqual(len(r['table'][2,0]),21);self.assertEqual(len(r['table'][1,1]),27)
    def test_reject_overwriting_result(self):
        from experiments.r3_002 import execute
        with tempfile.TemporaryDirectory() as td,self.assertRaises(ValueError):execute(Path(td))
    def test_proof_dependencies_are_acyclic(self):
        d=json.loads((ROOT/'research/r3-002/result-registry.json').read_text());n={x['id']:x for x in d['nodes']};done=set();active=set()
        def go(k):
            if k in d['imported_ids']:return
            self.assertIn(k,n);self.assertNotIn(k,active)
            if k in done:return
            active.add(k)
            for x in n[k]['dependencies']:go(x)
            active.remove(k);done.add(k)
        for k in n:go(k)
if __name__=='__main__':unittest.main()
