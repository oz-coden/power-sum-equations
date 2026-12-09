"""Author-side regression and exhaustive small-box checks for the Phase 2 audit.

The arithmetic/predicate oracle here does not call the generating implementation
or the production certificate checker to obtain expected solution sets.
"""
import copy
from functools import lru_cache
import itertools as it
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from powersum.v2 import Equation as E, Subject as S, FILTERS, pad_zero, properties
from powersum.maps import query, guarantee, merge_guarantees, invalidate_dependents
from powersum.map_views import slice_map
from verification.map_checker import check as check_map
from verification.view_checker import check as check_view
from verification.dependencies import validate_review, impact

ROOT = Path(__file__).resolve().parents[1]
MASKS = [dict(zip(FILTERS, bits)) for bits in it.product((False, True), repeat=5)]


def power(a, n):
    value = 1
    for _ in range(n):
        value *= a
    return value


@lru_cache(maxsize=4096)
def candidates(n, p, q, c, domain, H):
    values = range(1, H + 1) if domain == 'positive' else range(H + 1) if domain == 'nonnegative' else range(-H, H + 1)
    found = []
    for z in it.product(values, repeat=p + q):
        x, y = z[:p], z[p:]
        terms = tuple(power(a, n) for a in x) + tuple(-power(a, n) for a in y)
        if sum(terms) != c:
            continue
        flags = {'nonzero': any(a != 0 for a in z), 'primitive': bool(z) and math.gcd(*z) == 1,
                 'nontrivial': not (c == 0 and sorted(x) == sorted(y)),
                 'cancellation_reduced': all(a != b for a in x for b in y),
                 'indecomposable': all(sum(terms[i] for i in selected) != 0
                                      for size in range(1, len(z))
                                      for selected in it.combinations(range(len(z)), size))}
        found.append((x, y, flags))
    return tuple(found)


def oracle(subject):
    e = subject.equation
    found = set()
    for x, y, flags in candidates(e.n, e.p, e.q, e.c, e.domain, subject.height):
        if any(getattr(subject, flag) and not flags[flag] for flag in FILTERS):
            continue
        if subject.quotient != 'ordered':
            x, y = tuple(sorted(x)), tuple(sorted(y))
            if subject.quotient == 'storage' and e.p == e.q and e.c == 0:
                x, y = min((x, y), (y, x))
        found.add((x, y))
    return found


class RemediationTests(unittest.TestCase):
    def assert_sound(self, subject, cap, verify=True):
        truth = len(oracle(subject))
        record = query(subject, finite_cap=cap)
        g = record['guarantee']
        self.assertFalse(g['infinite'])
        self.assertLessEqual(int(g['lower']), truth)
        if g['upper'] is not None:
            self.assertGreaterEqual(int(g['upper']), truth)
        if verify:
            self.assertTrue(check_map(record, subject.to_dict())['valid'])
        return record, truth

    def test_H01_all_domains_quotients_predicate_conjunctions(self):
        cases = 0
        for p, q in [(0, 0), (2, 0), (1, 1), (2, 1), (2, 2)]:
            for domain, H, quotient, flags in it.product(
                    ['positive', 'nonnegative', 'integer'], [0, 1, 2],
                    ['ordered', 'side', 'storage'], MASKS):
                subject = S(E(0, p, q, p - q, domain), H, quotient, **flags)
                for cap in (0, 100_000):
                    # Validate every symbolic result; sample full witness-heavy records.
                    self.assert_sound(subject, cap, verify=cap == 0 or H <= 1)
                    cases += 1
        self.assertEqual(cases, 8640)
        for quotient in ['side', 'storage']:
            subject = S(E(0, 2, 0, 2), 1000, quotient)
            record = query(subject)
            self.assertEqual(record['guarantee']['lower'], '501501')
            self.assertTrue(check_map(record)['valid'])
            bad = copy.deepcopy(record)
            for g in [bad['guarantee'], bad['claims'][0]['guarantee']]:
                g['lower'] = g['upper'] = '1002001'
            bad['display'] = '1002001'
            with self.assertRaises(ValueError):
                check_map(bad)
        balanced = query(S(E(0, 1, 1), 1000, 'storage'))
        self.assertEqual(balanced['guarantee']['lower'], '501501')

    def test_direct_enumeration_budget_boundaries(self):
        for H, cap in it.product([0, 1, 2], [0, 1, 3, 4, 5, 8, 9, 10]):
            for quotient in ['ordered', 'side', 'storage']:
                self.assert_sound(S(E(0, 1, 1), H, quotient), cap)
        # Real default-cap boundaries: 316^2=99856; 317^2=100489.
        for domain, below, above in [('nonnegative', 315, 316), ('positive', 316, 317), ('integer', 157, 158)]:
            for H in (below, above):
                size = H if domain == 'positive' else H + 1 if domain == 'nonnegative' else 2 * H + 1
                record = query(S(E(0, 1, 1, 0, domain), H, 'storage'))
                self.assertEqual(record['guarantee']['lower'], str(size * (size + 1) // 2))
                self.assertEqual(bool(record['inapplicable_or_limited_methods']), size * size > 100_000)
                if H == above:
                    self.assertTrue(check_map(record)['valid'])

    def test_H02_quantifier_contract_and_coverage(self):
        for quant in ['all_splits', 'exists_split']:
            for fixed in [{'c': 0, 'p': 1}, {'c': 0, 'q': 1}]:
                with self.assertRaises(ValueError):
                    slice_map('n', 'k', [0], [2], fixed=fixed, split_quantifier=quant)
            for x, y, fixed in [('p', 'k', {'n': 0, 'c': 0}), ('q', 'n', {'k': 2, 'c': 0}), ('n', 'c', {'p': 1, 'q': 1})]:
                with self.assertRaises(ValueError):
                    slice_map(x, y, [0], [2], fixed=fixed, split_quantifier=quant)
            view = slice_map('n', 'k', [0], [0, 2], fixed={'c': 0}, split_quantifier=quant)
            self.assertEqual(view['cells'][1][0]['existence'], 'no' if quant == 'all_splits' else 'yes')
            self.assertEqual(len(view['cells'][0][0]['members']), 1)
            self.assertTrue(check_view(view)['valid'])
            for transform in ('missing', 'duplicate', 'empty', 'wrong_label'):
                bad = copy.deepcopy(view)
                members = bad['cells'][1][0]['members']
                if transform == 'missing': members.pop()
                elif transform == 'duplicate': members[-1] = copy.deepcopy(members[0])
                elif transform == 'empty': members.clear()
                else: bad['cells'][1][0]['display'] = '可' if quant == 'all_splits' else '不可'
                with self.assertRaises(ValueError): check_view(bad)
        for vals in ([], [0, 0], [False]):
            with self.assertRaises(ValueError):
                slice_map('n', 'k', vals, [2], fixed={'c': 0}, split_quantifier='all_splits')

    def test_H02_unknown_member_aggregation(self):
        exists = slice_map('n', 'k', [6], [3], fixed={'c': 0}, domain='positive', split_quantifier='exists_split')
        all_splits = slice_map('n', 'k', [6], [3], fixed={'c': 0}, domain='positive', split_quantifier='all_splits')
        self.assertEqual(exists['cells'][0][0]['existence'], 'unknown')
        self.assertEqual(all_splits['cells'][0][0]['existence'], 'no')
        for view in (exists, all_splits): self.assertTrue(check_view(view)['valid'])
        known = slice_map('n', 'k', [6], [6], fixed={'c': 0}, domain='positive', split_quantifier='exists_split')
        self.assertEqual(known['cells'][0][0]['existence'], 'yes')
        self.assertTrue(check_view(known)['valid'])
        weakened = slice_map('n', 'k', [1], [2], fixed={'c': 0}, split_quantifier='all_splits')
        cell = weakened['cells'][0][0]
        member = cell['members'][0]
        # Discarding information is sound; it cannot be aggregated as a positive proof.
        member.update(claims=[], witnesses=[], guarantee=guarantee(), existence='unknown',
                      display='？', unknown_reason='method_inconclusive', open_problem=None)
        cell.update(existence='unknown', display='？')
        self.assertTrue(check_view(weakened)['valid'])

    def test_H03_signed_scopes_all_predicate_conjunctions(self):
        cases = 0
        for n, H, quotient, flags in it.product(range(1, 5), range(3), ['ordered', 'side', 'storage'], MASKS):
            s = S(E(n, 1, 1, 0, 'integer'), H, quotient, **flags)
            for cap in (0, 100_000):
                self.assert_sound(s, cap)
                cases += 1
        self.assertEqual(cases, 2304)
        for n, flag in it.product([1, 2, 3, 4], FILTERS):
            s = S(E(n, 1, 1, 0, 'integer'), 1000, **{flag: True})
            r = query(s)
            self.assertEqual(r['existence'], 'unknown')
            self.assertEqual(r['unknown_reason'], 'resource_limit')
            self.assertIsNone(r['guarantee']['upper'])
            self.assertTrue(check_map(r)['valid'])
        self.assertTrue(S(E(2, 1, 1, 0, 'integer'), 1000, cancellation_reduced=True).contains((1,), (-1,)))

    def test_H04_empty_and_nonempty_zero_padding(self):
        for n in [1, 2, 6]:
            for x, y in [((), ()), ((0,), ()), ((1,), (1,)), ((2,), ())]:
                c = sum(power(v, n) for v in x) - sum(power(v, n) for v in y)
                e = E(n, len(x), len(y), c)
                before = properties(e, x, y)
                for a, b in [(0, 0), (1, 0), (0, 2)]:
                    f, xx, yy = pad_zero(e, x, y, a, b)
                    after = properties(f, xx, yy)
                    if x or y or not a + b:
                        self.assertEqual((before['height'], before['gcd']), (after['height'], after['gcd']))
                    else:
                        self.assertEqual((before['height'], before['gcd']), (None, None))
                        self.assertEqual((after['height'], after['gcd']), (0, 0))
                    self.assertEqual(any(x + y), any(xx + yy))
        from powersum.v2 import scale
        e = E(1, 0, 0)
        f, x, y = scale(e, (), (), 2)
        self.assertEqual((properties(f, x, y)['height'], properties(f, x, y)['gcd']), (None, None))

    def test_M01_declared_dependencies_and_artifact_impacts(self):
        self.assertEqual(validate_review(), {'proposition_reviews': 37, 'inference_rule_reviews': 16})
        nodes = json.loads((ROOT / 'research/references/propositions.json').read_text())['nodes']
        for key, expected in [('T201', ['T202', 'C073']), ('T206', ['T210', 'C081'])]:
            affected = invalidate_dependents(nodes, [key])
            self.assertTrue(set(expected) <= set(affected))
            report = impact([key])
            self.assertEqual(report['affected_nodes'], affected)
            self.assertTrue(report['map_cells'])
            self.assertTrue(report['view_members'])
        self.assertTrue(impact(['T206'])['inference_certificates'])
        bad = copy.deepcopy(nodes); bad[0]['dependencies'] = [bad[0]['id']]
        with self.assertRaises(ValueError): invalidate_dependents(bad, [])

    def test_M02_complete_public_validation_and_CLI(self):
        original = query(S(E(2, 1, 1)))
        bads = []
        for field, value in [('infinite', 1), ('upper', False), ('lower', 1)]:
            r = copy.deepcopy(original); r['guarantee'][field] = value; bads.append(r)
        r = copy.deepcopy(original); r['claims'][0]['extra'] = 1; bads.append(r)
        r = copy.deepcopy(original); r['status'] = 'invented'; bads.append(r)
        r = copy.deepcopy(original); r['status'] = 'not_investigated'; r['display'] = '—'; bads.append(r)
        r = copy.deepcopy(original); r['status'] = 'out_of_scope'; r['display'] = '—'; bads.append(r)
        for value in [['NONEXISTENT'], ['R001'], ['R001', 'R001']]:
            r = copy.deepcopy(original); r['claims'][0]['reference_ids'] = value; bads.append(r)
        r = copy.deepcopy(original); r['claims'][0]['proof_id'] = 'T999'; bads.append(r)
        for field in original:
            r = copy.deepcopy(original); del r[field]; bads.append(r)
        for n in [True, 2.0]:
            r = copy.deepcopy(original); r['subject']['equation']['n'] = n; bads.append(r)
        for r in bads:
            with self.assertRaises(ValueError): check_map(r)
        expected = copy.deepcopy(original['subject']); expected['quotient'] = 'side'
        with self.assertRaises(ValueError): check_map(original, expected)
        verdict = check_map(original, original['subject'])
        self.assertTrue(verdict['schema_validated'] and verdict['reference_ids_checked'] and verdict['external_subject_bound'])
        with tempfile.TemporaryDirectory() as directory:
            sub, rec = Path(directory) / 'subject.json', Path(directory) / 'record.json'
            sub.write_text(json.dumps(original['subject'])); rec.write_text(json.dumps(original))
            valid = subprocess.run([sys.executable, '-m', 'verification.map_checker', str(sub), str(rec)], cwd=ROOT, capture_output=True)
            self.assertEqual(valid.returncode, 0)
            rec.write_text(json.dumps(bads[0]))
            invalid = subprocess.run([sys.executable, '-m', 'verification.map_checker', str(sub), str(rec)], cwd=ROOT, capture_output=True)
            self.assertNotEqual(invalid.returncode, 0)

    def test_L01_status_and_literature_scope(self):
        limited = query(S(E(6, 5, 1, 0, 'positive'), 60))
        self.assertEqual((limited['existence'], limited['unknown_reason'], limited['open_problem']), ('unknown', 'resource_limit', None))
        global_record = query(S(E(6, 5, 1, 0, 'positive')))
        self.assertEqual(global_record['open_problem']['claim_id'], 'C007')
        self.assertEqual(global_record['unknown_reason'], 'open_in_cited_literature')
        bad = copy.deepcopy(limited)
        bad['unknown_reason'] = global_record['unknown_reason']; bad['open_problem'] = global_record['open_problem']
        with self.assertRaises(ValueError): check_map(bad)
        for flags in MASKS[1:]:
            r = query(S(E(6, 5, 1, 0, 'positive'), **flags))
            self.assertEqual((r['unknown_reason'], r['open_problem']), ('method_inconclusive', None))
        finite_empty = query(S(E(6, 5, 1, 0, 'positive'), 8))
        self.assertEqual((finite_empty['existence'], finite_empty['unknown_reason']), ('no', None))
        outside = query(S(E(2, 1, 1, 0, 'integer')))
        self.assertEqual((outside['status'], outside['unknown_reason']), ('out_of_scope', 'out_of_scope'))
        for r in [limited, global_record, finite_empty, outside]: self.assertTrue(check_map(r)['valid'])

    def test_randomized_scope_bounds_and_guarantee_merges(self):
        rng = random.Random(20261208)
        for index in range(2000):
            n, k, H = rng.randrange(7), rng.randrange(5), rng.randrange(3)
            p = rng.randrange(k + 1)
            domain = rng.choice(['positive', 'nonnegative', 'integer'])
            s = S(E(n, p, k - p, rng.randrange(-3, 4), domain), H,
                  rng.choice(['ordered', 'side', 'storage']), **rng.choice(MASKS))
            cap = rng.choice([0, 1, 3, 4, 5, 9, 100_000])
            self.assert_sound(s, cap)
        outside_cases = 0
        for n, k, c, quotient, flags in it.product(range(7), range(4), [-4, 0, 4], ['ordered', 'side', 'storage'], [MASKS[0], MASKS[-1]]):
            for p in range(k + 1):
                r = query(S(E(n, p, k-p, c, 'integer'), quotient=quotient, **flags))
                self.assertEqual(r['status'], 'out_of_scope')
                self.assertTrue(check_map(r)['valid'])
                outside_cases += 1
        self.assertEqual(outside_cases, 1260)
        for left, right in [(guarantee(2), guarantee(0, 1)), (guarantee(0, 5), guarantee(1, None, True))]:
            with self.assertRaises(ValueError): merge_guarantees([left, right])
        self.assertEqual(merge_guarantees([guarantee(2, 9), guarantee(4, 7)]), guarantee(4, 7))


if __name__ == '__main__':
    unittest.main()
