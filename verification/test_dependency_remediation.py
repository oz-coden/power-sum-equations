"""Regression and mutation probes for typed artifact and explicit-ID references.

These are implementation-owner tests, not a new independent audit. Temporary
fixtures preserve the accepted theorem texts and the checked-in catalogue.
"""
import copy
import csv
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import deque

from powersum.map_views import slice_map
from verification.dependencies import (
    ROOT, REFERENCE_ROLES, IMPACT_ROOTS, closure, extract_ids, impact,
    record_references, validate_review,
)
from verification.view_checker import check as check_view

FIXTURE_FILES = (
    'research/references/propositions.json',
    'research/references/references.csv',
    'research/references/dependency-review.csv',
    'research/references/inference-rules.json',
    'research/theory/phase1-propositions.md',
    'research/theory/phase2-propositions.md',
    'verification/inference_checker.py',
)


def fixture(directory):
    root = Path(directory)
    for name in FIXTURE_FILES:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, root / name)
    return root


def edit_review(root, key, change):
    path = root / 'research/references/dependency-review.csv'
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    change(next(r for r in rows if r['proposition_id'] == key))
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)


def resolve(value, pointer):
    for key in pointer.lstrip('/').split('/'):
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


class DependencyRemediationTests(unittest.TestCase):
    def test_ascii_ID_boundaries_and_Markdown(self):
        yes = {
            'T999を用いる。': {'T999'}, 'T999 を用いる。': {'T999'},
            '命題T201による。': {'T201'}, '（T201）': {'T201'},
            'T201/T103': {'T201', 'T103'}, 'T201、T103': {'T201', 'T103'},
            '[T201](phase2-propositions.md#T201)': {'T201'},
            '`T201` と **T103**': {'T201', 'T103'},
            'C007・R006・K201・P05': {'C007', 'R006', 'K201', 'P05'},
        }
        for text, expected in yes.items():
            with self.subTest(text=text): self.assertEqual(extract_ids(text), expected)
        for text in ['AT201', 'T201_A', '_T201', 'T2010', 'T20', 'T0201',
                     'T201x', 't201', 'TT201', 'T２０１', 'T20１', 'P005', 'P5']:
            with self.subTest(text=text): self.assertEqual(extract_ids(text), set())

    def test_unicode_numeric_extensions_are_not_partial_ids(self):
        for token in ['T201１', 'P05１', 'T201٠', 'T201１2', '１T201',
                      'T２０１', 'T20１', 'T201²', 'T999１']:
            with self.subTest(token=token): self.assertEqual(extract_ids(token), set())
        self.assertEqual(extract_ids('命題T201による。P05を使う。'), {'T201', 'P05'})
        self.assertEqual(extract_ids('T201一部・T103三番・T201Ⅳ'), {'T201','T103'})
        self.assertEqual(validate_review(), {'proposition_reviews': 37, 'inference_rule_reviews': 16})

    def test_unknown_ID_rejected_without_Japanese_space(self):
        for text in ['T999を用いる。', 'T999 を用いる。', '命題T999による。',
                     '（T999）', '`T999`', '[T999](#T999)', 'T201/T999']:
            with self.subTest(text=text), tempfile.TemporaryDirectory() as temp:
                root = fixture(temp)
                p = root / 'research/theory/phase1-propositions.md'
                p.write_text(p.read_text().replace('## T102', text + '\n\n## T102', 1))
                with self.assertRaises(ValueError): validate_review(root)

    def test_reference_roles_and_corrupt_review_rejection(self):
        with (ROOT / 'research/references/dependency-review.csv').open() as stream:
            rows = {r['proposition_id']: r for r in csv.DictReader(stream)}
        expected = {
            'T202': {'premise_references': 'T201', 'comparison_references': 'T103'},
            'T205': {'premise_references': 'T219', 'counterexample_references': 'T107'},
            'T217': {'related_method_references': 'T110;T111;T112', 'premise_references': ''},
        }
        for key, fields in expected.items():
            for name, value in fields.items(): self.assertEqual(rows[key][name], value)
        self.assertEqual(validate_review(), {'proposition_reviews': 37, 'inference_rule_reviews': 16})
        corruptions = [
            lambda r: r.update(premise_references='', comparison_references='T103;T201'),
            lambda r: r.update(textual_references='T201'),
            lambda r: r.update(explanation_references='T201'),
            lambda r: r.update(premise_references='T103;T201', comparison_references=''),
            lambda r: r.update(source_references='T103', comparison_references=''),
            lambda r: r.update(review_rationale=''),
            lambda r: r.update(proof_dependencies='T201'),
        ]
        for change in corruptions:
            with tempfile.TemporaryDirectory() as temp:
                root = fixture(temp); edit_review(root, 'T202', change)
                with self.assertRaises(ValueError): validate_review(root)
        # No mathematical dependencies were added just because more IDs are seen.
        old = json.loads(subprocess.check_output(
            ['git', 'show', '0daec6a9127ff7c109af07e599b97b0e05663052:research/references/propositions.json'],
            cwd=ROOT, text=True))
        current = json.loads((ROOT / 'research/references/propositions.json').read_text())
        self.assertEqual(old, current)
        before_rules = json.loads(subprocess.check_output(
            ['git', 'show', '0daec6a9127ff7c109af07e599b97b0e05663052:research/references/inference-rules.json'],
            cwd=ROOT, text=True))['rules']
        after_rules = json.loads((ROOT / 'research/references/inference-rules.json').read_text())['rules']
        self.assertEqual([(r['id'], r['dependencies']) for r in before_rules],
                         [(r['id'], r['dependencies']) for r in after_rules])

    def test_all_node_closures_against_independent_BFS(self):
        nodes = json.loads((ROOT / 'research/references/propositions.json').read_text())['nodes']
        reverse = {n['id']: set() for n in nodes}
        for node in nodes:
            for parent in node['dependencies']: reverse[parent].add(node['id'])
        for start in reverse:
            found = {start}; pending = deque([start])
            while pending:
                for child in reverse[pending.popleft()] - found:
                    found.add(child); pending.append(child)
            self.assertEqual(closure(nodes, [start]), found)
            self.assertEqual(set(impact([start])['affected_nodes']), found)
        for mode in ['missing', 'cycle', 'duplicate']:
            bad = copy.deepcopy(nodes)
            if mode == 'missing': bad[0]['dependencies'] = ['T999']
            elif mode == 'cycle':
                bad[0]['dependencies'] = [bad[1]['id']]; bad[1]['dependencies'] = [bad[0]['id']]
            else: bad.append(copy.deepcopy(bad[0]))
            with self.assertRaises(ValueError): closure(bad, [])
        with self.assertRaises(ValueError): impact(['T999'])

    def test_required_map_impacts_are_typed_and_localized(self):
        cases = [('T217', 'MAP042', 'necessary_condition', 'T217'),
                 ('T217', 'MAP046', 'necessary_condition', 'T217'),
                 ('T112', 'MAP043', 'necessary_condition', 'T112'),
                 ('T108', 'MAP043', 'necessary_condition', 'T112'),
                 ('C007', 'MAP043', 'open_problem', 'C007'),
                 ('T112', 'MAP044', 'guarantee', 'T112')]
        for start, cell, kind, ref in cases:
            report = impact([start]); uses = report['map_cells'][cell]
            self.assertTrue(any(u['kind'] == kind and u['reference_id'] == ref for u in uses))
            self.assertFalse(report['automatic_disabling_performed'])
        for start in ['T201', 'T206']:
            report = impact([start]); self.assertTrue(report['view_members'])
            self.assertTrue(any(u['kind'] == 'guarantee' for items in report['map_cells'].values() for u in items))
        uses = impact(['T217'])['map_cells']['MAP042']
        self.assertEqual(uses, [{'kind': 'necessary_condition', 'reference_id': 'T217',
                                 'path': '/necessary_conditions/0/proof_id'}])

    def test_valid_unsaved_views_cover_metadata_and_guarantees(self):
        views = {
            'primitive': slice_map('n', 'p', [6], [5], fixed={'q': 1, 'c': 0}, filters={'primitive': True}),
            'literature': slice_map('n', 'p', [6], [5], fixed={'q': 1, 'c': 0}, domain='positive'),
            'finite': slice_map('n', 'p', [6], [5], fixed={'q': 1, 'c': 0}, domain='positive', height=8),
        }
        with tempfile.TemporaryDirectory() as temp:
            data = Path(temp); shutil.copytree(ROOT / 'datasets/phase-2', data, dirs_exist_ok=True)
            for name, view in views.items():
                self.assertTrue(check_view(view)['valid'])
                (data / 'views' / (name + '-probe.json')).write_text(json.dumps(view))
            for start, name, kinds in [('T217', 'primitive', {'necessary_condition'}),
                                       ('T112', 'literature', {'necessary_condition'}),
                                       ('C007', 'literature', {'open_problem'}),
                                       ('T112', 'finite', {'guarantee', 'necessary_condition'})]:
                entries = impact([start], data_dir=data)['view_members'][name + '-probe.json']
                self.assertEqual((entries[0]['row'], entries[0]['column'], entries[0]['member']), (0, 0, 0))
                self.assertEqual({u['kind'] for u in entries[0]['references']}, kinds)
            uses = impact(['R006'], data_dir=data)['view_members']['literature-probe.json'][0]['references']
            self.assertEqual({u['kind'] for u in uses}, {'source_citation'})

    def test_source_changes_do_not_disable_mathematical_nodes(self):
        report = impact(['R006'])
        self.assertEqual(report['affected_nodes'], [])
        self.assertEqual(report['affected_inference_rules'], [])
        self.assertEqual(report['changed_source_ids'], ['R006'])
        self.assertTrue(report['node_source_citations'])
        self.assertEqual(report['map_cells']['MAP043'], [
            {'kind': 'source_citation', 'owner_kind': 'open_problem',
             'reference_id': 'R006', 'path': '/open_problem/reference_ids/0'}])
        mixed = impact(['R006', 'T112'])
        self.assertEqual({u['kind'] for u in mixed['map_cells']['MAP043']},
                         {'necessary_condition', 'source_citation'})

    def test_schema_ID_inventory_and_pointer_resolution(self):
        schema = json.loads((ROOT / 'verification/map-record-v2.schema.json').read_text())
        names = set()
        def walk(value):
            if isinstance(value, dict):
                for key in value.get('properties', {}):
                    if key.endswith('_id') or key.endswith('_ids'): names.add(key)
                for child in value.values(): walk(child)
            elif isinstance(value, list):
                for child in value: walk(child)
        walk(schema)
        self.assertEqual(names, {'proof_id', 'claim_id', 'reference_ids'})
        records = [c['record'] for c in json.loads((ROOT / 'datasets/phase-2/map.json').read_text())['cells']]
        for p in (ROOT / 'datasets/phase-2/views').glob('*.json'):
            records.extend(m for row in json.loads(p.read_text())['cells'] for c in row for m in c['members'])
        for record in records:
            refs = record_references(record)
            self.assertEqual(len(refs), len({r['path'] for r in refs}))
            for ref in refs: self.assertEqual(resolve(record, ref['path']), ref['reference_id'])
        # All schema reference fields are exercised, including repeated citations at distinct paths.
        example = copy.deepcopy(records[0])
        example.update(claims=[{'proof_id': 'T218', 'reference_ids': ['R006', 'R006']}],
                       necessary_conditions=[{'proof_id': 'T217'}],
                       open_problem={'claim_id': 'C007', 'reference_ids': ['R006']})
        refs = record_references(example)
        self.assertEqual(len(refs), 6)
        self.assertEqual({r['kind'] for r in refs},
                         {'guarantee', 'necessary_condition', 'open_problem', 'source_citation'})

    def test_unknown_artifact_references_are_not_silently_ignored(self):
        for kind in ['guarantee', 'necessary_condition', 'open_problem', 'source_citation']:
            with tempfile.TemporaryDirectory() as temp:
                data = Path(temp); shutil.copytree(ROOT / 'datasets/phase-2', data, dirs_exist_ok=True)
                path = data / 'map.json'; value = json.loads(path.read_text())
                cell = next(c['record'] for c in value['cells'] if c['cell_id'] == 'MAP043')
                if kind == 'guarantee': cell['claims'] = [{'proof_id': 'T999', 'reference_ids': []}]
                elif kind == 'necessary_condition': cell['necessary_conditions'][0]['proof_id'] = 'T999'
                elif kind == 'open_problem': cell['open_problem']['claim_id'] = 'C999'
                else: cell['open_problem']['reference_ids'] = ['R999']
                path.write_text(json.dumps(value))
                with self.assertRaises(ValueError): impact(['T201'], data_dir=data)

    def test_saved_mathematics_and_cli(self):
        baseline = '0daec6a9127ff7c109af07e599b97b0e05663052'
        paths = ['datasets/phase-2/map.json'] + [str(p.relative_to(ROOT)) for p in (ROOT / 'datasets/phase-2/views').glob('*.json')]
        for name in paths:
            old = json.loads(subprocess.check_output(['git', 'show', baseline + ':' + name], cwd=ROOT, text=True))
            new = json.loads((ROOT / name).read_text())
            if name.endswith('/map.json'):
                self.assertEqual([c['record'] for c in old['cells']], [c['record'] for c in new['cells']])
                for before, after in zip(old['cells'], new['cells']):
                    self.assertEqual(after['history'][:len(before['history'])], before['history'])
            else: self.assertEqual(old, new)
        run = subprocess.run([sys.executable, '-m', 'verification.dependencies', 'T217'], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('MAP042', json.loads(run.stdout)['map_cells'])
        replay = subprocess.run([sys.executable, 'verification/reproduce_dependency_findings.py', '--expect-fixed'],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertEqual(set(IMPACT_ROOTS), {'T201', 'T206', 'T217', 'T112', 'T108', 'C007', 'R006'})


if __name__ == '__main__': unittest.main()
