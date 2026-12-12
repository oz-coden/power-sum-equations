"""Raw parsing contracts for the R3-005 saved export pair only."""
import csv
import io
import unittest
from unittest.mock import patch

from verification.check_r3_005_evidence import ROOT
from verification.r3_005_inputs import (
    ArchiveInputError, CSVInputError, JSONInputError, STEMS, SUBJECTS,
    csv_rows, parse_json, read_exports,
)
from verification.r3_005_input_regression import cases, pack
from verification.r3_005_view import validate_pair


class InputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT/'verification/evidence/r3-005-m01/browser-exports.zip').read_bytes()
        cls.items = read_exports(cls.raw)

    def test_duplicate_keys_even_nested_and_escaped(self):
        for raw in [b'{"a":1,"a":1}', br'{"a":1,"\u0061":2}', b'[{"a":1,"a":null}]']:
            with self.assertRaisesRegex(JSONInputError, 'duplicate JSON key'):
                parse_json(raw)

    def test_hidden_constants_fail_during_parse(self):
        for token in [b'NaN', b'Infinity', b'-Infinity']:
            with self.assertRaisesRegex(JSONInputError, 'non-standard'):
                parse_json(b'{"p":'+token+b',"p":3}')

    def test_encoding_and_termination(self):
        for raw in [b'\xff', b'{} []', b'1e9999', b'\xef\xbb\xbf{}', b'{\x00}\x00']:
            with self.assertRaises(JSONInputError):
                parse_json(raw)
        self.assertEqual(parse_json(b' \r\n { "k" : "NaN" }\t'), {'k':'NaN'})

    def test_structure_before_lookup(self):
        with patch('zipfile.ZipFile.read', side_effect=AssertionError('early lookup')):
            for stem, name, group, layer, members in cases(self.items):
                if layer == 'zip':
                    with self.subTest(slot=stem, case=name), self.assertRaises(ArchiveInputError):
                        read_exports(pack(members))

    def test_permuted_members_and_quoted_crlf(self):
        reversed_items = read_exports(pack(list(self.items.items())[::-1]))
        total = 0
        for stem, subject in zip(STEMS, SUBJECTS, strict=True):
            view = parse_json(reversed_items[stem+'.json'])
            rows = list(csv.reader(io.StringIO(reversed_items[stem+'.csv'].decode())))
            quoted = io.StringIO()
            csv.writer(quoted, quoting=csv.QUOTE_ALL, lineterminator='\r\n').writerows(rows)
            total += validate_pair(quoted.getvalue().encode(), view, subject)
        self.assertEqual(total, 434)

    def test_csv_width_and_headers(self):
        for stem, name, group, layer, members in cases(self.items):
            if layer == 'csv':
                with self.subTest(slot=stem, case=name), self.assertRaises(CSVInputError):
                    csv_rows(dict(members)[stem+'.csv'])

    def test_all_rejection_layers(self):
        from verification.r3_005_input_regression import layer_of
        observed = set()
        for stem, name, group, layer, members in cases(self.items):
            with self.subTest(slot=stem, case=name):
                try:
                    exports = read_exports(pack(members))
                    view = parse_json(exports[stem+'.json'])
                    validate_pair(exports[stem+'.csv'], view, SUBJECTS[STEMS.index(stem)])
                except (AssertionError, ValueError) as error:
                    self.assertEqual(layer_of(error), layer)
                    observed.add((stem, name))
                else:
                    self.fail('invalid pair accepted')
        self.assertEqual(len(observed), 132)
