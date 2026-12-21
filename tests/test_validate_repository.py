"""Synthetic examples only. No external framework, receipt, or network access."""

import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from scripts import validate_repository as validator

ROW = "fixtures/crosswalk-row/valid-minimal.json"
SOURCE = "fixtures/framework-source/valid-minimal.json"
ROW_SCHEMA = "schemas/crosswalk_row.schema.json"


class ExampleTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for folder in ("schemas", "fixtures"):
            shutil.copytree(validator.ROOT / folder, self.root / folder)
        self.row = json.loads((self.root / ROW).read_text(encoding="utf-8"))
        self.source = json.loads((self.root / SOURCE).read_text(encoding="utf-8"))
        self.enterContext(patch.object(validator, "ROOT", self.root))

    def check(self, path, value):
        (self.root / path).write_text(json.dumps(value), encoding="utf-8")
        return validator.check_examples()

    def test_examples_and_closed_engine_vocabulary(self):
        self.assertEqual(validator.check_examples(), [])
        for mapping in ("direct", "partial", "gap", "conflict", "not_applicable"):
            with self.subTest(mapping=mapping):
                self.assertEqual(
                    self.check(ROW, self.row | {"mapping_type": mapping}), []
                )
        for mapping in ("strong", "exact", "hypothesis", None, ["partial"]):
            with self.subTest(mapping=mapping):
                self.assertEqual(
                    self.check(ROW, self.row | {"mapping_type": mapping}),
                    [f"{ROW}: invalid mapping_type"],
                )

    def test_required_fields(self):
        for path, example, optional in (
            (ROW, self.row, "gap_or_conflict"),
            (SOURCE, self.source, "notes"),
        ):
            for key in example.keys() - {optional}:
                with self.subTest(path=path, key=key):
                    reduced = example.copy()
                    del reduced[key]
                    self.assertEqual(
                        self.check(path, reduced), [f"{path}: missing {key}"]
                    )
                    for value in (" \t", False, None):
                        self.assertEqual(
                            self.check(path, example | {key: value}),
                            [f"{path}: invalid {key}"],
                        )
            self.check(path, example)

    def test_optional_fields(self):
        row = self.row.copy()
        row.pop("gap_or_conflict", None)
        self.assertEqual(self.check(ROW, row), [])
        self.assertEqual(self.check(ROW, row | {"gap_or_conflict": None}), [])
        self.assertEqual(
            self.check(ROW, row | {"gap_or_conflict": {}}),
            [f"{ROW}: invalid gap_or_conflict"],
        )
        self.check(ROW, row)
        self.assertEqual(self.check(SOURCE, self.source | {"notes": ""}), [])
        self.assertEqual(
            self.check(SOURCE, self.source | {"notes": None}),
            [f"{SOURCE}: invalid notes"],
        )

    def test_confidence_bounds_and_precision(self):
        for value in (0, 0.5, 1):
            self.assertEqual(self.check(ROW, self.row | {"confidence": value}), [])
        for value in (True, False, "0.5", -1, 2, [], {}):
            self.assertEqual(
                self.check(ROW, self.row | {"confidence": value}),
                [f"{ROW}: invalid confidence"],
            )
        for literal in ("1.00000000000000000001", "-1e-400", "1e400"):
            text = json.dumps(self.row | {"confidence": "NUMBER"}).replace(
                '"NUMBER"', literal
            )
            (self.root / ROW).write_text(text, encoding="utf-8")
            self.assertEqual(validator.check_examples(), [f"{ROW}: invalid confidence"])

    def test_packet_and_corpus_fields_are_not_discarded(self):
        for key in (
            "record_kind",
            "payload_kind",
            "admission_state",
            "referent",
            "capability",
            "catalog_observation",
            "source_observation",
            "do_not_infer",
        ):
            self.assertEqual(
                self.check(ROW, self.row | {key: "example"}),
                [f"{ROW}: unexpected field"],
            )
        self.check(ROW, self.row)
        self.assertEqual(
            self.check(SOURCE, self.source | {"owner": "example"}),
            [f"{SOURCE}: unexpected field"],
        )

    def test_extra_nested_example(self):
        second = "fixtures/crosswalk-row/group/other.json"
        (self.root / second).parent.mkdir()
        self.assertEqual(self.check(second, []), [f"{second}: expected a JSON object"])

    def test_reject_ambiguous_or_invalid_json(self):
        data = json.dumps(self.row).encode()
        for raw in (
            b"{",
            b"\xff",
            b'{"row_id":"other",' + data[1:],
            b"NaN",
            b"Infinity",
            b"-Infinity",
        ):
            (self.root / ROW).write_bytes(raw)
            self.assertEqual(validator.check_examples(), [f"invalid JSON: {ROW}"])

    def test_schema_must_be_present_and_supported(self):
        path = self.root / ROW_SCHEMA
        schema = json.loads(path.read_text(encoding="utf-8"))
        path.unlink()
        expected = [f"unreadable or unsupported schema: {ROW_SCHEMA}"]
        self.assertEqual(validator.check_examples(), expected)
        for change in (
            {"additionalProperties": True},
            {"required": ["unknown"]},
            {"allOf": []},
            {"properties": schema["properties"] | {"notes": {"type": "array"}}},
        ):
            self.assertEqual(self.check(ROW_SCHEMA, schema | change), expected)

    def test_minimal_examples_are_required(self):
        for path in (ROW, SOURCE):
            (self.root / path).unlink()
            self.assertIn(f"missing required file: {path}", validator.check_required())

    def test_jsonl_errors_preserve_line_numbers_without_echoing_values(self):
        (self.root / "test.jsonl").write_bytes(
            b'{}\n\n{"k":1,"k":"example"}\n{"n":NaN}\n\xff\n{"ok":true}\n'
        )
        self.assertEqual(
            validator.check_jsonl(),
            [f"invalid JSONL: test.jsonl:{n}" for n in (3, 4, 5)],
        )

    def test_cli_status(self):
        for name in validator.REQUIRED:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        with redirect_stdout(StringIO()):
            self.assertEqual(validator.main(), 0)
        self.check(ROW, self.row | {"confidence": True})
        with redirect_stderr(StringIO()) as stderr:
            self.assertEqual(validator.main(), 1)
        self.assertIn(f"FAIL {ROW}: invalid confidence", stderr.getvalue())
