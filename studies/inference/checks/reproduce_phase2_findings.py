#!/usr/bin/env python3
"""Reproduce all seven Phase 2 findings against a selected checkout.

This is author-side regression evidence, not an independent re-audit. An older
checkout can be selected with --repo without modifying either checkout's files.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def evaluate(root):
    sys.path.insert(0, str(root))
    from powersum.v2 import Equation as E, Subject as S, properties, pad_zero
    from powersum.maps import query, invalidate_dependents
    from powersum.map_views import slice_map
    from verification.map_checker import check
    out = {'checked_sha': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
           'working_tree_dirty': bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=root, text=True).strip()),
           'scope': 'author-side seven-finding regression; not independent audit'}
    paths=['powersum/maps.py','powersum/map_views.py','powersum/v2.py','powersum/model.py',
           'verification/map_checker.py','verification/subject_contract.py','verification/map-record-v2.schema.json',
           'research/theory/phase2-propositions.md','research/references/propositions.json',
           'research/references/claims.csv','research/references/references.csv']
    out['selected_input_sha256']={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths}
    record = query(S(E(0, 2, 0, 2), 1000, 'side'))
    out['H01'] = {'reported_count': record['guarantee']['lower'], 'correct_count': '501501',
                  'checker_accepts': check(record)['valid']}
    quantifiers = []
    for quant, p in [('all_splits', 1), ('exists_split', 0)]:
        try:
            value = slice_map('n', 'k', [0], [2], fixed={'c': 0, 'p': p}, split_quantifier=quant)
            quantifiers.append({'quantifier': quant, 'input_rejected': False,
                                'result': value['cells'][0][0]['existence']})
        except ValueError:
            quantifiers.append({'quantifier': quant, 'input_rejected': True})
    out['H02'] = quantifiers
    s = S(E(2, 1, 1, 0, 'integer'), 1000, cancellation_reduced=True)
    record = query(s)
    out['H03'] = {'existence': record['existence'], 'upper': record['guarantee']['upper'],
                  'witness_verified': s.contains((1,), (-1,)), 'true_ordered_count': 2000}
    e = E(1, 0, 0, 0)
    f, x, y = pad_zero(e, (), (), 1, 0)
    source, target = properties(e, (), ()), properties(f, x, y)
    proof = (root / 'research/theory/phase2-propositions.md').read_text()
    out['H04'] = {'before': {k: source[k] for k in ('height', 'gcd')},
                  'after': {k: target[k] for k in ('height', 'gcd')},
                  'nonempty_condition_explicit': '元が非空なら高さとgcdを保つ' in proof}
    graph = json.loads((root / 'research/references/propositions.json').read_text())
    out['M01'] = {key: invalidate_dependents(graph['nodes'], [key]) for key in ['T201', 'T206']}
    original = query(S(E(2, 1, 1)))
    accepted = {}
    for label in ['integer_infinite', 'extra_field', 'invalid_status', 'unknown_reference']:
        bad = copy.deepcopy(original)
        if label == 'integer_infinite': bad['guarantee']['infinite'] = 1
        elif label == 'extra_field': bad['claims'][0]['extra'] = 'invalid'
        elif label == 'invalid_status': bad['status'] = 'invented'
        else: bad['claims'][0]['reference_ids'] = ['NONEXISTENT']
        try:
            check(bad)
        except ValueError:
            accepted[label] = False
        else:
            accepted[label] = True
    out['M02'] = {'invalid_records_accepted': accepted}
    limited = query(S(E(6, 5, 1, 0, 'positive'), 60))
    out['L01'] = {'unknown_reason': limited['unknown_reason'], 'open_problem': limited.get('open_problem')}
    return out


def assert_fixed(out):
    assert out['H01']['reported_count'] == out['H01']['correct_count']
    assert all(item['input_rejected'] for item in out['H02'])
    assert out['H03']['existence'] == 'unknown' and out['H03']['upper'] is None
    assert out['H03']['witness_verified']
    assert out['H04']['nonempty_condition_explicit']
    assert {'T202', 'C073'} <= set(out['M01']['T201'])
    assert {'T210', 'C081'} <= set(out['M01']['T206'])
    assert not any(out['M02']['invalid_records_accepted'].values())
    assert out['L01'] == {'unknown_reason': 'resource_limit', 'open_problem': None}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--expect-fixed', action='store_true')
    args = parser.parse_args()
    result = evaluate(args.repo.resolve())
    if args.expect_fixed:
        assert_fixed(result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
