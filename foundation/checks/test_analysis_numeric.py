"""Implementation-owner tests with a separate Python Decimal ordering oracle.

JavaScript's built-in String defines the documented interpretation of Number
inputs. The target comparator never generates the Python expected ordering.
"""
import gzip
import json
import random
import subprocess
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def node(source, value):
    result = subprocess.run(['node', '-e', source], cwd=ROOT, input=json.dumps(value),
                            text=True, capture_output=True, timeout=45, check=True)
    return json.loads(result.stdout)


class NumericReferenceTests(unittest.TestCase):
    def test_seeded_decimal_matrix_and_order_laws(self):
        rng = random.Random(20261210)
        values = ['0', '-0', '0.00', '-0e999', '1', '01', '+1.0', '1e0', '.2', '0.11',
                  '-0.2', '-.11', '1e-400', '-1e-400', '5e-324', '1e-323',
                  str(2**53), str(2**53 + 1), str(2**53) + '.5',
                  str(2**53 + 1) + '.0', '1e308', '-1e308', '1e400', '-1e400',
                  0, -0.0, 0.2, 0.11, -0.2, -0.11, 5e-324, 1.7976931348623157e308]
        for _ in range(160):
            coefficient = rng.randrange(-10**35, 10**35)
            exponent = rng.randrange(-1000, 1001)
            values.append(f'{coefficient}e{exponent:+}')
        # Equal values with different coefficient/exponent spellings.
        values.extend(['12.3400', '1234e-2', '0.1234e2', '-12.3400', '-1234e-2'])
        result = node("""
const fs=require('node:fs'),C=require('./analysis/contracts.js');
const xs=JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify({spellings:xs.map(String),
  matrix:xs.map(a=>xs.map(b=>C.compareNumeric(a,b))),
  mixed:xs.map(a=>xs.map(b=>C.compare(a,b)))}));
""", values)
        expected_values = [Decimal(s) for s in result['spellings']]
        expected = [[(a > b) - (a < b) for b in expected_values] for a in expected_values]
        self.assertEqual(result['matrix'], expected)
        self.assertEqual(result['mixed'], expected)
        for _ in range(20000):
            a, b, c = (rng.randrange(len(values)) for _ in range(3))
            ab, ba = result['matrix'][a][b], result['matrix'][b][a]
            self.assertEqual(ab, -ba)
            if ab <= 0 and result['matrix'][b][c] <= 0:
                self.assertLessEqual(result['matrix'][a][c], 0)
            if ab == 0:
                self.assertEqual(result['matrix'][a][c], result['matrix'][b][c])

    def test_real_dataset_numeric_orders_against_decimal(self):
        manifest = json.loads((ROOT/'datasets/phase-3/manifest.json').read_text())
        cases = []
        for e in manifest['datasets']:
            rows = [json.loads(line) for line in gzip.decompress((ROOT/'datasets/phase-3'/e['path']).read_bytes()).splitlines()]
            keys = [k for k in ['c', 'n', 'total_seconds', 'forward_seconds', 'inverse_seconds', 'candidate_total'] if k in e['fields']]
            for key in keys:
                selected = []
                for row in rows:
                    value = row.get(key)
                    if value is None or isinstance(value, (bool, dict, list)):
                        continue
                    try:
                        if not Decimal(str(value)).is_finite():
                            continue
                    except Exception:
                        continue
                    selected.append({'id': row['record_id'], 'value': value,
                                     'series': str(row.get('algorithm', row.get('n', 'all')))})
                if selected:
                    cases.append({'dataset': e['id'], 'key': key, 'rows': selected})
        result = node("""
const fs=require('node:fs'),C=require('./analysis/contracts.js');
const cases=JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify(cases.map(c=>({dataset:c.dataset,key:c.key,
  rows:c.rows.map(r=>({...r,spelling:String(r.value)})),
  order:[...c.rows].sort((a,b)=>C.compareNumeric(a.value,b.value)).map(r=>r.id),
  table:[...c.rows].sort((a,b)=>C.compare(a.value,b.value)).map(r=>r.id)}))));
""", cases)
        self.assertGreaterEqual(len(result), 30)
        for case in result:
            expected = sorted(case['rows'], key=lambda r: Decimal(r['spelling']))
            self.assertEqual(case['order'], [r['id'] for r in expected], (case['dataset'], case['key']))
            self.assertEqual(case['table'], case['order'])
            # Restriction of a total numeric ordering to each series agrees too.
            index = {r['id']: r for r in case['rows']}
            by_series = {}
            for record_id in case['order']:
                row = index[record_id]
                by_series.setdefault(row['series'], []).append(Decimal(row['spelling']))
            for values in by_series.values():
                self.assertEqual(values, sorted(values))


if __name__ == '__main__':
    unittest.main()
