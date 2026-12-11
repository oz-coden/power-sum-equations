"""Meaningful direct arithmetic and provenance regressions for R3-001."""
import copy,gzip,json,math,tempfile,unittest
from collections import Counter
from pathlib import Path
from powersum.r3_residues import metrics,signed_family,members,family,block
from .r3_001_checker import unit_group,group_block,plus,positive_tau
ROOT=Path(__file__).resolve().parents[1]
class R3001(unittest.TestCase):
 def test_formula_fibers_against_all_bases(self):
  for M in range(2,101):
   for m in range(1,13):
    f=Counter(pow(x,m,M) for x in range(M));r=metrics(m,M);self.assertEqual(r['fiber_histogram'],[[str(k),str(v)] for k,v in sorted(Counter(f.values()).items())]);self.assertEqual(r['negation_invariant'],set(f)=={(-v)%M for v in f})
 def test_cardinality_minimum_period_and_transient(self):
  from .r3_001_checker import factor
  for M in range(2,65):
   fs=factor(M);A=max(a for _,a in fs);lam=math.lcm(*(2**(a-2) if p==2 and a>=3 else (p-1)*p**(a-1) for p,a in fs));sequence=[len({pow(x,m,M) for x in range(M)}) for m in range(A,A+2*lam)]
   self.assertEqual(next(P for P in range(1,lam+1) if all(sequence[i]==sequence[i+P] for i in range(lam))),lam)
   if A>1:self.assertNotEqual(len({pow(x,A-1,M) for x in range(M)}),len({pow(x,A-1+lam,M) for x in range(M)}))
 def test_bitsets_against_different_positive_sum_partition(self):
  for M in [4,7,9,16,25]:
   for m in [0,1,2,3,4,6]:
    R,table,tau=signed_family(m,M,4);P=[{0}]
    for k in range(4):P.append(plus(P[-1],set(R),M))
    for p,q in table:self.assertEqual(members(table[p,q],M),sorted(plus(P[p],{(-r)%M for r in P[q]},M)))
    self.assertEqual(tau,positive_tau(m,M))
 def test_family_equivalence_keeps_whole_group_in_one_block(self):
  mapping={}
  for M in range(2,1501):
   self.assertEqual(family(M),unit_group(M));self.assertEqual(block(M),group_block(M));key=json.dumps(family(M));mapping.setdefault(key,block(M));self.assertEqual(mapping[key],block(M))
 def test_equal_density_is_not_set_equality(self):
  R={pow(x,2,4) for x in range(4)};a=plus(R,R,4);b=plus(R,{(-x)%4 for x in R},4);self.assertEqual(len(a),len(b));self.assertNotEqual(a,b)
 def test_square_two_power_closed_counts(self):
  for a in range(2,9):
   M=2**a;R={pow(x,2,M) for x in range(M)};self.assertEqual(len(plus(R,R,M)),2**(a-1)+1);self.assertEqual(len(plus(R,{(-x)%M for x in R},M)),3*2**(a-2))
 def test_uniform_counterexample_and_zero_peak_counterexample(self):
  r=metrics(2,4);self.assertTrue(r['uniform_fibers']);self.assertFalse(r['permutation']);r=metrics(2,3);self.assertGreater(int(r['fiber_max']),int(r['zero_fiber']))
 def test_zero_degree_does_not_saturate(self):
  R,table,tau=signed_family(0,9,10);self.assertIsNone(tau)
  for (p,q),bits in table.items():self.assertEqual(members(bits,9),[(p-q)%9])
 def test_three_power_coset_gain_and_excluded_boundary(self):
  for a in range(1,5):
   M=3**a
   for m in [v for v in range(a,13) if math.gcd(v,2*3**(a-1))==2]:
    R={pow(x,m,M) for x in range(M)};self.assertEqual(R,{0}|set(range(1,M,3)));self.assertEqual(len(plus(R,R,M)),2*3**(a-1)+1);self.assertEqual(len(plus(R,{(-v)%M for v in R},M)),M)
  R={pow(x,2,27) for x in range(27)};self.assertEqual(len(plus(R,R,27)),21)
 def test_r4_scalar_height_rejected_without_other_changes(self):
  from .r4_001_checker import semantic
  read=lambda p:json.loads((ROOT/p).read_text());f=read('datasets/r4-001/finite-verification.json');l=read('datasets/r4-001/boundary-overlay.json');f['solutions']['height']='33'
  with self.assertRaises(ValueError):semantic(f,l,read('datasets/phase-4/boundary-guarantees.json'),read('experiments/r4_001-spec.json'))
 def test_new_local_proof_ids_do_not_collide(self):
  r=json.loads((ROOT/'research/r3-001/result-registry.json').read_text());ids=[n['id'] for n in r['nodes']];self.assertEqual(len(ids),len(set(ids)));self.assertEqual(set(ids),{f'R3-001-P{i:02d}' for i in range(1,7)})
if __name__=='__main__':unittest.main()
