#!/usr/bin/env python3
"""Independent finite oracles, transition contracts and adversarial certificates."""
import copy
import csv
import itertools as it
import json
import math
from collections import Counter
from pathlib import Path
import sys
import unittest
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from powersum.model import (Equation, reference_solutions, properties, normal_form, side_orbit,
                            exchange, scale, gcd_reduce, append_common, cancel_common, count_solutions)
from powersum.modular import generate, request_for, sixth_structure_certificate, enumerate_residue_tuples, passes_congruences
from powersum.counting import linear_box_count, degree_zero_count, crt_pair
from verification.certificate_checker import check, load_json


def mul_power(a, n):
    v = 1
    for _ in range(n):
        v *= a
    return v


def recursive_oracle(eq, values):
    """Recursive labelled-coordinate enumeration with repeated multiplication."""
    found = set()
    def visit(prefix, total):
        if len(prefix) == eq.k:
            if total == eq.c:
                found.add((prefix[:eq.p], prefix[eq.p:]))
            return
        sign = 1 if len(prefix) < eq.p else -1
        for a in values:
            visit(prefix+(a,), total+sign*mul_power(a, eq.n))
    visit((), 0)
    return found


def mask_indecomposable(n, x, y):
    terms = [mul_power(a, n) for a in x]+[-mul_power(a, n) for a in y]
    for size in range(1, len(terms)):
        for indexes in it.combinations(range(len(terms)), size):
            if sum(terms[i] for i in indexes) == 0:
                return False
    return True


class Phase1Tests(unittest.TestCase):
    def test_counts_against_recursive_oracle(self):
        cases = 0
        for n in range(5):
            for k in range(5):
                for p in range(k+1):
                    for c in (-3, 0, 1, 4):
                        eq = Equation(n, p, k-p, c)
                        actual = reference_solutions(eq, 4)
                        expected = recursive_oracle(eq, range(1, 5))
                        self.assertEqual(actual, expected)
                        attrs = count_solutions(eq, actual)
                        self.assertEqual(attrs['indecomposable'], sum(mask_indecomposable(n, *s) for s in expected))
                        # Ordered orbit sizes depend on repeated coordinates.
                        orbits = {side_orbit(*s) for s in expected}
                        weight = 0
                        for x, y in orbits:
                            a = math.factorial(p)//math.prod(math.factorial(v) for v in Counter(x).values())
                            b = math.factorial(k-p)//math.prod(math.factorial(v) for v in Counter(y).values())
                            weight += a*b
                        self.assertEqual(weight, len(actual))
                        cases += 1
        self.assertEqual(cases, 300)

    def test_supplementary_domains(self):
        for domain, values in [('integer', range(-2, 3)), ('nonnegative', range(3))]:
            for n in (1, 2, 3):
                for c in (-2, 0, 3):
                    eq = Equation(n, 2, 1, c, domain)
                    self.assertEqual(reference_solutions(eq, 2), recursive_oracle(eq, values))
        with self.assertRaises(ValueError):
            reference_solutions(Equation(0, 1, 0, 1, 'nonnegative'), 2)
        with self.assertRaises(ValueError):
            Equation(0, 1, 0, 1, 'integer').value((0,), ())

    def test_closed_boundary_counts(self):
        checked = 0
        for height in range(5):
            for k in range(6):
                for p in range(k+1):
                    distribution = Counter(sum(z[:p])-sum(z[p:]) for z in it.product(range(1, height+1), repeat=k))
                    for c in range(-8, 9):
                        self.assertEqual(linear_box_count(p, k-p, c, height), distribution[c])
                        self.assertEqual(degree_zero_count(p, k-p, c, height), sum(1 for _ in it.product(range(1,height+1),repeat=k)) if c == 2*p-k else 0)
                        checked += 1
        self.assertEqual(checked, 1785)

    def test_transformations_and_orbit_conventions(self):
        for n in range(4):
            for p, q in [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2)]:
                for values in it.product(range(1, 4), repeat=p+q):
                    x, y = values[:p], values[p:]
                    eq = Equation(n, p, q, sum(a**n for a in x)-sum(a**n for a in y))
                    canonical = normal_form(eq, x, y)
                    self.assertTrue(eq.is_solution(*canonical))
                    self.assertEqual(canonical, normal_form(eq, *canonical))
                    e, xx, yy = exchange(eq, x, y)
                    self.assertTrue(e.is_solution(xx, yy))
                    self.assertEqual(exchange(e, xx, yy), (eq, x, y))
                    e, xx, yy = scale(eq, x, y, 2)
                    self.assertTrue(e.is_solution(xx, yy))
                    self.assertEqual(properties(e, xx, yy)['indecomposable'], mask_indecomposable(n, x, y))
                    e, xx, yy = append_common(eq, x, y, [2])
                    self.assertTrue(e.is_solution(xx, yy))
                    e, xx, yy = cancel_common(e, xx, yy)
                    self.assertTrue(e.is_solution(xx, yy))
                    self.assertFalse(set(xx) & set(yy))
                    if n and p+q:
                        e, xx, yy = gcd_reduce(eq, x, y)
                        self.assertTrue(e.is_solution(xx, yy))
                        self.assertTrue(properties(e, xx, yy)['primitive'])
        e = Equation(2, 1, 0, 4)
        reduced, x, y = gcd_reduce(e, (2,), ())
        self.assertEqual(reduced.c, 1)
        self.assertFalse(e.is_solution(x, y))
        balanced = Equation(2, 1, 1)
        self.assertEqual(count_solutions(balanced, reference_solutions(balanced, 4))['ordered'], 4)
        zero = Equation(0, 1, 1)
        counts = count_solutions(zero, reference_solutions(zero, 4))
        self.assertEqual((counts['ordered'], counts['side_orbits'], counts['storage_orbits']), (16, 16, 10))

    def test_gcd_count_decomposition(self):
        for n in range(1, 4):
            for p, q in [(1, 0), (1, 1), (2, 1), (2, 2)]:
                for c in (-4, 0, 4):
                    eq = Equation(n, p, q, c)
                    for height in (2, 4, 6):
                        expected = len(reference_solutions(eq, height))
                        actual = 0
                        for d in range(1, height+1):
                            if c % d**n:
                                continue
                            smaller = Equation(n, p, q, c//d**n)
                            actual += sum(properties(smaller, *s)['primitive'] is True for s in reference_solutions(smaller, height//d))
                        self.assertEqual(actual, expected)

    def test_all_legacy_records(self):
        with (ROOT/'datasets/known-solutions.csv').open() as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            e = Equation(*(int(row[k]) for k in ['n','p','q','c']))
            x, y = [tuple(int(v) for v in json.loads(row[k])) for k in ['x_json','y_json']]
            a = properties(e, x, y)
            self.assertEqual(a['primitive'], {'true':True,'false':False,'not_applicable':None}[row['primitive']])
            self.assertEqual(a['indecomposable'], mask_indecomposable(e.n, x, y))
            self.assertEqual(normal_form(e, x, y), (x, y))
        self.assertEqual(len(rows), 27)

    def test_certificate_against_direct_residues(self):
        for n in range(5):
            for p, q in [(0,0),(1,0),(1,1),(2,1),(2,2)]:
                for m in range(2, 8):
                    for primitive in [False, True] if p+q else [False]:
                        eq = Equation(n, p, q, -3)
                        req = request_for(eq,m,primitive=primitive)
                        cert = generate(req)
                        self.assertTrue(check(cert,req)['valid'])
                        expected = set()
                        for z in it.product(range(m), repeat=p+q):
                            if primitive and math.gcd(m,*z) != 1:
                                continue
                            expected.add((sum(mul_power(a,n) for a in z[:p])-sum(mul_power(a,n) for a in z[p:])) % m)
                        self.assertEqual(cert['condition']['admissible_targets'], sorted(expected))
        self.assertEqual(len(enumerate_residue_tuples(request_for(Equation(3,3,0,4),3))['accepted']),9)

    def test_nonuniform_and_huge_bounds(self):
        for domain, bounds in [('positive',[{'lower':'2','upper':'1'},{'lower':'1','upper':'5'}]),
                               ('integer',[{'lower':'-4','upper':'3'},{'lower':'1','upper':'2'}]),
                               ('positive',[{'lower':str(10**100),'upper':str(10**100+3)},{'lower':'2','upper':'2'}])]:
            for m in (2,5,9):
                eq = Equation(2,1,1,3,domain)
                req = request_for(eq,m,bounds=bounds)
                cert = generate(req)
                self.assertTrue(check(cert,req)['valid'])
                domains = [range(int(b['lower']),int(b['upper'])+1) for b in bounds]
                direct = sorted({(x*x-y*y)%m for x,y in it.product(*domains)})
                self.assertEqual(cert['condition']['admissible_targets'],direct)

    def test_corrupt_certificates_rejected(self):
        request = request_for(Equation(3,3,0,4),9)
        original = generate(request)
        corrupt = []
        bad = copy.deepcopy(original); bad.pop('evidence'); corrupt.append(bad)
        bad = copy.deepcopy(original); bad['schema_version']='99'; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['kind']='unknown'; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['request']['equation']['c']='5'; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['request']['modulus']=7; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['request']['domain']='integer'; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['request']['bounds']=[{'lower':'1','upper':'8'} for _ in range(3)]; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['request']['primitive']=True; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['evidence']['coordinate_residues'][0].pop(); corrupt.append(bad)
        bad = copy.deepcopy(original); bad['evidence']['layers'].pop(); corrupt.append(bad)
        bad = copy.deepcopy(original); bad['evidence']['layers'][0][0][0]=True; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['evidence']['layers'][-1].append([4,1]); corrupt.append(bad)
        bad = copy.deepcopy(original); bad['evidence']['signed_power_gcd_images'][0][0][0]=2; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['condition']['target_feasible']=True; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['condition']['admissible_targets'].append(4); corrupt.append(bad)
        bad = copy.deepcopy(original); bad['generation']={}; corrupt.append(bad)
        bad = copy.deepcopy(original); bad['extra']='unrecognized'; corrupt.append(bad)
        for bad in corrupt:
            with self.assertRaises(ValueError):
                check(bad,request)
        structure = sixth_structure_certificate()
        self.assertTrue(check(structure,structure['request'])['valid'])
        for field,value in [('minimum_multiples_of_42',3),('target_coprime_to',84),('lifted_moduli',['64','9','7'])]:
            bad = copy.deepcopy(structure);bad['condition'][field]=value
            with self.assertRaises(ValueError): check(bad,structure['request'])
        bad = copy.deepcopy(structure);bad['evidence'][0]['admissible_unit_masks'].pop()
        with self.assertRaises(ValueError): check(bad,structure['request'])
        alternate = copy.deepcopy(structure['request']);alternate['primitive']=False
        with self.assertRaises(ValueError): check(structure,alternate)

    def test_congruence_composition_and_crt(self):
        for m in range(1,10):
            for n in range(1,10):
                for a,b in it.product(range(m),range(n)):
                    result = crt_pair(a,m,b,n)
                    expected = [z for z in range(math.lcm(m,n)) if z % m == a and z % n == b]
                    self.assertEqual(result, (expected[0],math.lcm(m,n)) if expected else None)
        eq = Equation(1,1,0,0)
        two = sum(passes_congruences(eq,(x,),(),[2]) for x in range(1,9))
        four = sum(passes_congruences(eq,(x,),(),[4]) for x in range(1,9))
        both = sum(passes_congruences(eq,(x,),(),[2,4]) for x in range(1,9))
        self.assertEqual((two,four,both),(4,2,2))
        self.assertNotEqual(both*8,two*four)

    def test_parameter_validation(self):
        for params in [(True,1,0,0),(-1,1,0,0),(2,-1,1,0),(2,1,1,1.0)]:
            with self.assertRaises(ValueError): Equation(*params)
        with self.assertRaises(ValueError): Equation(2,1,0).is_solution((True,),())
        with self.assertRaises(ValueError): gcd_reduce(Equation(2,1,0,0,'nonnegative'),(0,),())
        with self.assertRaises(ValueError): request_for(Equation(2,0,0),7,primitive=True)
        with self.assertRaises(ValueError): request_for(Equation(2,1,0),1)
        with self.assertRaises(ValueError): reference_solutions(Equation(6,5,1),1000)

    def test_strict_json_parser(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'invalid.json'
            for text in ['{"a":1,"a":2}','{"a":NaN}','{"a":Infinity}']:
                path.write_text(text)
                with self.assertRaises(ValueError): load_json(path)

    def test_sixth_lower_bound_and_generalization(self):
        sums=[]
        for positions in it.product(range(5),repeat=3):
            minimum=[math.prod(ell for j,ell in enumerate((2,3,7)) if positions[j]!=i) for i in range(5)]
            sums.append(sum(mul_power(a,6) for a in minimum))
        self.assertEqual(min(sums),11071405801)
        self.assertLess(47**6,min(sums))
        self.assertEqual(next(f for f in range(48,100) if math.gcd(f,42)==1),53)
        # The same unit-count proof applies to n divisible by 6 and <=6 summands.
        for n in [6,12,18]:
            for p in range(1,7):
                for ell,m in [(2,8),(3,9),(7,7)]:
                    self.assertTrue(all(pow(r,n,m)==int(r%ell!=0) for r in range(m)))
                    for bits in it.product((0,1),repeat=p+1):
                        if any(bits) and (sum(bits[:-1])-bits[-1])%m==0:
                            self.assertEqual((sum(bits[:-1]),bits[-1]),(1,1))

    def test_valuation_minimum(self):
        # Include -c as an additional term; a unique minimum valuation cannot sum to 0.
        def valuation(a,ell):
            out=0
            while a%ell==0:
                a//=ell;out+=1
            return out
        for n in range(1,5):
            for z in it.product(range(1,5),repeat=3):
                terms=[mul_power(z[0],n),mul_power(z[1],n),-mul_power(z[2],n)]
                c=sum(terms)
                if c:terms.append(-c)
                for ell in [2,3,5,7]:
                    vals=[valuation(abs(t),ell) for t in terms]
                    self.assertGreaterEqual(vals.count(min(vals)),2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
