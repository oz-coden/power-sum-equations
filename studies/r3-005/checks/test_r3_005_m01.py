"""M01 saved observation regression; old research evidence remains immutable."""
import json
import unittest
import zipfile
from pathlib import Path

from verification.r3_005_m01_fixtures import mutations
from verification.r3_005_view import expected_view, validate_pair, validate_view

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / 'verification/evidence/r3-005/browser-exports.zip'


class SavedViewTests(unittest.TestCase):
    def fixtures(self):
        with zipfile.ZipFile(LEGACY) as archive:
            examples = []
            for subject in [(37, 3, 3), (127, 6, 6)]:
                stem = '-'.join(map(str, subject))
                examples.append((subject, json.loads(archive.read(stem + '.json')), archive.read(stem + '.csv')))
            return examples

    def test_two_valid_views_and_all434_csv_points(self):
        self.assertEqual(sum(validate_pair(csv, view, subject) for subject, view, csv in self.fixtures()), 434)

    def test_all_fields_and_provenance_mutations(self):
        examples = self.fixtures()
        for i, (subject, view, csv) in enumerate(examples):
            for name, bad, ui_valid in mutations(view, examples[1-i][1]):
                with self.subTest(subject=subject, mutation=name):
                    with self.assertRaises((ValueError, AssertionError)):
                        validate_pair(csv, bad, subject)
                    if ui_valid:
                        self.assertEqual(validate_view(bad), bad)
                    else:
                        with self.assertRaises(ValueError):
                            validate_view(bad)

    def test_csv_from_other_observation_is_rejected(self):
        examples = self.fixtures()
        for i, (subject, view, _) in enumerate(examples):
            with self.assertRaises((ValueError, AssertionError)):
                validate_pair(examples[1-i][2], view, subject)

    def test_e01_residue_semantics_remain_enforced(self):
        subject, view, raw = self.fixtures()[0]
        import csv, io
        rows = list(csv.DictReader(io.StringIO(raw.decode())))
        rows[0]['residue'] = str((int(rows[0]['residue']) + 1) % 37)
        buf = io.StringIO();writer = csv.DictWriter(buf, rows[0].keys());writer.writeheader();writer.writerows(rows)
        with self.assertRaises(AssertionError):
            validate_pair(buf.getvalue().encode(), view, subject)

    def test_booleans_and_nonintegers_never_alias_subject_integers(self):
        for subject in [(True, 3, 3), (37, True, 3), (37, 3, False), (37, 3.0, 3), (37, '3', 3)]:
            with self.assertRaises(ValueError):expected_view(*subject)

    def test_complete_contract_has_exactly_existing_nine_fields(self):
        view = expected_view(37, 3, 3)
        self.assertEqual(set(view), {'version','P','m','p','q','family_id','generation_sha','input_hash','origin'})
        self.assertEqual(view['generation_sha'], '1f69708f6406769a4436f4a8737f5c9777807af7')
        self.assertEqual(view['input_hash'], 'fa6bc27d5137cc1bfc08648a64fc0c9c883a4128bc36e81fa42fc820873408c7')

    def test_m01_archive(self):
        import subprocess
        self.assertEqual(LEGACY.read_bytes(), subprocess.check_output(['git','show','d918a07db4c0d24b21af5171935c895a95fb6c33:'+LEGACY.relative_to(ROOT).as_posix()],cwd=ROOT))

if __name__ == '__main__':unittest.main()
