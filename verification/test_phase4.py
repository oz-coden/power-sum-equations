"""Finite counterexample checks of the new ordinary proofs and contract boundaries."""
import copy,gzip,json,math,tempfile,unittest
from collections import Counter
from itertools import product
from pathlib import Path
from powersum.residue4 import profile,count_formula,periodic_contract,reach,factors,valuation
from powersum.v2 import Equation,Subject
from powersum.search import solve
from verification.phase4_residue_checker import direct,reach_direct,read
from verification.phase4_research_checker import family

class Phase4(unittest.TestCase):
    def test_full_image_fibers(self):
        for M,m in product(range(2,130),range(0,22)):
            with self.subTest(M=M,m=m):self.assertEqual(profile(m,M),dict(direct(m,M)));self.assertEqual(count_formula(m,M),len(direct(m,M)))
    def test_prime_power_layers(self):
        self.assertEqual(profile(2,9),{0:3,1:2,4:2,7:2})
        self.assertEqual(profile(2,8),{0:2,1:4,4:2})
        for M in [128,243,625,729]:
            for m in [1,2,3,6,11,64,99,200]:self.assertEqual(profile(m,M),dict(direct(m,M)))
    def test_strict_dedicated_contract(self):
        for m,M in [(True,8),(2,False),(-1,8),(201,8),(3,1),(3,10001),(2.0,8)]:
            with self.assertRaises(ValueError):profile(m,M)
        self.assertEqual(profile(99,81),dict(direct(99,81)))
        with self.assertRaises(ValueError):solve(Subject(Equation(65,1,0,1),1),'direct')
    def test_zero_and_empty(self):
        self.assertEqual(profile(0,9),{1:9})
        self.assertEqual(reach(0,2,1,8),{1});self.assertEqual(reach(0,0,0,8),{0})
        self.assertNotEqual(reach(0,2,1,8)|reach(0,1,1,8),reach(0,2,1,8))
    def test_crt_counts_and_fibers(self):
        for A,B in [(4,9),(8,25),(7,9)]:
            for m in [0,1,2,6,64]:
                F=profile(m,A*B);a,b=profile(m,A),profile(m,B)
                self.assertEqual(len(F),len(a)*len(b))
                for r in F:self.assertEqual(F[r],a[r%A]*b[r%B])
        self.assertNotEqual(len(profile(2,8)),len(profile(2,4))*len(profile(2,2)))
    def test_period_function_not_early(self):
        for M in range(2,130):
            A,L=periodic_contract(M)
            for m in range(A,A+3):self.assertTrue(all(pow(x,m,M)==pow(x,m+L,M) for x in range(M)))
            if A>1:self.assertTrue(any(pow(x,A-1,M)!=pow(x,A-1+L,M) for x in range(M)))
        self.assertNotEqual(pow(2,1,4),pow(2,3,4))
    def test_sign_symmetry_criterion(self):
        for m,M in product(range(1,20),range(2,100)):
            R=set(direct(m,M));formula=m%2==1 or (M%4!=0 and all(valuation(m,2)<valuation(p-1,2) for p,a in factors(M) if p%2))
            self.assertEqual(R=={(-r)%M for r in R},bool(formula))
        self.assertNotEqual(reach(6,1,0,7),reach(6,0,1,7))
        self.assertEqual(len(reach(6,1,0,7)),len(reach(6,0,1,7)))
    def test_signed_and_saturation(self):
        for m,M,p,q in product([0,1,2,3,6],[4,7,8,9],range(3),range(3)):
            self.assertEqual(reach(m,p,q,M),reach_direct(m,p,q,M))
            self.assertEqual(reach(m,q,p,M),{(-r)%M for r in reach(m,p,q,M)})
            if m:self.assertLessEqual(reach(m,p,q,M),reach(m,p+1,q,M))
        for M in range(2,14):
            for p in range(M):self.assertEqual(len(reach(6,p,M-1-p,M)),M)
        self.assertEqual(len({(a+b)%8 for a in [0,4] for b in [0,4]}),2)
    def test_disjoint_gcd_count(self):
        for m,p,q,H in product([1,2,3],[0,1,2],[0,1,2],[0,1,3]):
            if p+q==0:continue
            N=family(m,p,q,H)[0][0];P={h:family(m,p,q,h)[4][0] for h in range(H+1)}
            self.assertEqual(N,1+sum(sum(v for mask,v in P[H//d].items() if mask&2) for d in range(1,H+1)))
    def test_filter_counterexample(self):
        s=Subject(Equation(2,1,2,0),1,nontrivial=True)
        self.assertTrue(s.contains((1,),(1,0)))
        self.assertFalse(Subject(Equation(2,2,2,0),1,nontrivial=True).contains((1,0),(1,0)))
    def test_literature_boundary_counterexample(self):
        sizes={M:len({pow(x,2,M) for x in range(M)}) for M in [1,2,4,8]}
        self.assertEqual(sizes,{1:1,2:2,4:2,8:3})
        self.assertNotEqual(sizes[8],2*sizes[4]+sizes[2]-2*sizes[1])

    def test_small_monomial_gap(self):
        for m in range(2,8):
            for x,y in product(range(15),repeat=2):
                c=x**m-y**m
                if 0<abs(c)<2**m-1:self.assertTrue(min(x,y)==0)
        self.assertEqual(7**3-6**3-5**3,2)

    def test_data_tampering(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);raw=b'{"x":"9007199254740993"}\n';(p/'d.gz').write_bytes(gzip.compress(raw));e={'path':'d.gz','bytes':len(raw),'rows':1,'sha256':hashlib.sha256(raw).hexdigest()}
            self.assertEqual(read(e,p)[0]['x'],'9007199254740993')
            for k,v in [('rows',2),('bytes',0),('sha256','f'*64)]:
                with self.assertRaises(ValueError):read({**e,k:v},p)

if __name__=='__main__':unittest.main()
