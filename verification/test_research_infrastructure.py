"""Focused tests for the V2 strict-input and content-lock primitives."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path

from powersum_research import (
    EvidenceFormatError,
    ResourceResolver,
    canonical_json_bytes,
    load_json,
    load_jsonl,
    parse_canonical_integer,
    parse_csv,
    read_zip_members,
)
from powersum_research.resources import load_lock
from powersum_research.studies import validate_study


def resource_record(resource_id: str, locator: str, payload: bytes) -> dict[str, object]:
    return {
        "resource_id": resource_id,
        "version": "1.0.0",
        "schema_id": "urn:test:schema:v1",
        "sha256": hashlib.sha256(payload).hexdigest(),
        "locator": locator,
        "dependencies": [],
    }


class StrictInputTests(unittest.TestCase):
    def test_json_duplicate_nonfinite_utf8_and_integer_precision(self):
        for payload in (
            b'{"a":1,"a":2}',
            br'{"a":1,"\u0061":2}',
            b'{"n":NaN}',
            b'{"n":Infinity}',
            b'{"n":-Infinity}',
            b'{"n":1e9999}',
            b"\xff",
            br'{"s":"\ud800"}',
        ):
            with self.subTest(payload=payload), self.assertRaises(EvidenceFormatError):
                load_json(payload)
        huge = 10**5000
        self.assertEqual(load_json(canonical_json_bytes({"n": huge}))["n"], huge)
        self.assertEqual(load_json(b'{"s":"\\ud83d\\ude00"}'), {"s": "\U0001f600"})
        with self.assertRaises(EvidenceFormatError):
            load_json(b'{}', max_bytes=1)
        with self.assertRaisesRegex(EvidenceFormatError, "digit limit"):
            load_json(b"9" * 1_000_001)

    def test_jsonl_requires_one_object_per_nonblank_line_and_obeys_limit(self):
        self.assertEqual(load_jsonl(b'{"x":1}\n{"x":2}\n'), [{"x": 1}, {"x": 2}])
        for payload in (b'{"x":1}\n\n{"x":2}', b'[]\n', b'{"x":1} {"x":2}\n'):
            with self.subTest(payload=payload), self.assertRaises(EvidenceFormatError):
                load_jsonl(payload)
        with self.assertRaises(EvidenceFormatError):
            load_jsonl(b'{"x":1}\n{"x":2}', max_records=1)

    def test_canonical_integer_and_csv_header_width_and_type(self):
        for text in ("+1", "01", "-0", " 1", "1.0", ""):
            with self.subTest(text=text), self.assertRaises(EvidenceFormatError):
                parse_canonical_integer(text)
        self.assertEqual(parse_canonical_integer("-123456789012345678901234567890"), -123456789012345678901234567890)
        header, rows = parse_csv(
            b"id,value\r\n1,900719925474099312345\r\n",
            expected_header=("id", "value"),
            integer_columns=("id", "value"),
        )
        self.assertEqual(header, ("id", "value"))
        self.assertEqual(rows[0]["value"], 900719925474099312345)
        huge = 10**5000
        huge_text = canonical_json_bytes(huge).decode("ascii").strip()
        _, huge_rows = parse_csv(
            f"id,value\n1,{huge_text}\n",
            expected_header=("id", "value"),
            integer_columns=("id", "value"),
        )
        self.assertEqual(huge_rows[0]["value"], huge)
        for payload in (
            b"id,id\n1,2\n",
            b"id,value\n1\n",
            b"id,value\n01,2\n",
            b"value,id\n2,1\n",
            b"id,value\n1,2,3\n",
        ):
            with self.subTest(payload=payload), self.assertRaises(EvidenceFormatError):
                parse_csv(payload, expected_header=("id", "value"), integer_columns=("id", "value"))
        with self.assertRaises(EvidenceFormatError):
            parse_csv(b"id,value\n1,2\n", expected_header=("id", "value"), max_rows=0)

    def test_zip_checks_exact_unique_safe_members_and_resource_limits(self):
        def pack(entries: list[tuple[str, bytes]]) -> bytes:
            output = __import__("io").BytesIO()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                with zipfile.ZipFile(output, "w") as archive:
                    for name, content in entries:
                        archive.writestr(name, content)
            return output.getvalue()

        valid = pack([("a.json", b"{}"), ("b.csv", b"x\n")])
        self.assertEqual(
            read_zip_members(valid, expected_members=("a.json", "b.csv"))["a.json"], b"{}"
        )
        invalid_archives = (
            pack([("a.json", b"{}"), ("a.json", b"{}"), ("b.csv", b"x\n")]),
            pack([("a.json", b"{}")]),
            pack([("a.json", b"{}"), ("b.csv", b"x\n"), ("extra", b"x")]),
            pack([("../a.json", b"{}"), ("b.csv", b"x\n")]),
        )
        for archive in invalid_archives:
            with self.subTest(size=len(archive)), self.assertRaises(EvidenceFormatError):
                read_zip_members(archive, expected_members=("a.json", "b.csv"))
        with self.assertRaises(EvidenceFormatError):
            read_zip_members(valid, expected_members=("a.json", "b.csv"), max_uncompressed_bytes=1)

    def test_bad_input_does_not_poison_next_parse(self):
        with self.assertRaises(EvidenceFormatError):
            load_json(b'{"x":1,"x":2}')
        self.assertEqual(load_json(b'{"x":3}'), {"x": 3})

    def test_published_json_schemas_are_strictly_parseable(self):
        root = Path(__file__).resolve().parents[1]
        for schema_path in (root / "schemas").glob("*.schema.json"):
            with self.subTest(schema=schema_path.name):
                schema = load_json(schema_path.read_bytes(), require_object=True)
                self.assertIn("$id", schema)


class ResourceLockTests(unittest.TestCase):
    def make_lock(self, resources: list[dict[str, object]]) -> bytes:
        return canonical_json_bytes(
            {"format": "powersum-resource-lock", "format_version": 1, "resources": resources}
        )

    def test_location_independent_resolution_digest_and_rebinding_rejection(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "moved" / "project"
            root.mkdir(parents=True)
            (root / "data.bin").write_bytes(b"exact bytes")
            lock_path = root / "resources.lock.json"
            lock_path.write_bytes(self.make_lock([resource_record("dataset/example", "data.bin", b"exact bytes")]))
            resolver = ResourceResolver(lock_path)
            self.assertEqual(resolver.verify_all(), {"resources": 1, "bytes": 11})
            self.assertEqual(resolver.read_bytes("dataset/example", "1.0.0"), b"exact bytes")
            limited = ResourceResolver(lock_path, max_resource_bytes=2)
            with self.assertRaisesRegex(EvidenceFormatError, "size limit"):
                limited.resolve("dataset/example", "1.0.0")
            (root / "data.bin").write_bytes(b"changed bytes")
            with self.assertRaisesRegex(EvidenceFormatError, "digest mismatch"):
                resolver.resolve("dataset/example", "1.0.0")

    def test_dependencies_must_pin_the_locked_digest_and_be_acyclic(self):
        first = resource_record("data/a", "a", b"a")
        second = resource_record("data/b", "b", b"b")
        second["dependencies"] = [
            {"resource_id": "data/a", "version": "1.0.0", "sha256": first["sha256"]}
        ]
        lock = load_lock(self.make_lock([first, second]))
        self.assertEqual(len(lock.resources), 2)

        second["dependencies"] = [
            {"resource_id": "data/a", "version": "1.0.0", "sha256": "0" * 64}
        ]
        with self.assertRaisesRegex(EvidenceFormatError, "digest mismatch"):
            load_lock(self.make_lock([first, second]))

        first["dependencies"] = [
            {"resource_id": "data/b", "version": "1.0.0", "sha256": second["sha256"]}
        ]
        second["dependencies"] = [
            {"resource_id": "data/a", "version": "1.0.0", "sha256": first["sha256"]}
        ]
        with self.assertRaisesRegex(EvidenceFormatError, "cycle"):
            load_lock(self.make_lock([first, second]))

    def test_lock_rejects_duplicate_keys_unknown_fields_and_escape_locators(self):
        with self.assertRaises(EvidenceFormatError):
            load_lock(b'{"format":"powersum-resource-lock","format":"oops","format_version":1,"resources":[]}')
        for locator in ("../outside", "data//file", "./file"):
            record = resource_record("data/a", locator, b"x")
            with self.subTest(locator=locator), self.assertRaises(EvidenceFormatError):
                load_lock(self.make_lock([record]))
        record = resource_record("data/a", "a", b"x")
        record["unknown"] = True
        with self.assertRaises(EvidenceFormatError):
            load_lock(self.make_lock([record]))

    def test_study_claims_and_dependencies_match_exact_lock_identities(self):
        resource = resource_record("dataset/example", "data.bin", b"evidence")
        lock = load_lock(self.make_lock([resource]))
        study = {
            "format": "powersum-study",
            "format_version": 1,
            "study_id": "bounded-example",
            "version": "1.0.0",
            "title": "A bounded example",
            "status": "exploratory",
            "scope": {"domain": "nonnegative-integers", "degree": 3},
            "resources": [
                {
                    "resource_id": resource["resource_id"],
                    "version": resource["version"],
                    "sha256": resource["sha256"],
                }
            ],
            "claims": [
                {
                    "claim_id": "OBS-1",
                    "title": "Finite observation",
                    "statement": "A bounded observation, not a theorem.",
                    "status": "observed",
                    "assumptions": ["height <= 2"],
                    "resources": ["dataset/example"],
                }
            ],
        }
        result = validate_study(canonical_json_bytes(study), lock)
        self.assertEqual((result.study_id, result.claim_count), ("bounded-example", 1))
        study["claims"][0]["status"] = "proven"
        study["resources"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(EvidenceFormatError, "not pinned"):
            validate_study(canonical_json_bytes(study), lock)


if __name__ == "__main__":
    unittest.main()
