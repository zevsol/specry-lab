import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 查看既有_yaml_的入口 import Diagnostic, load_project, validate_project


class ExistingYamlEntryTests(unittest.TestCase):
    def test_valid_fixture_loads_deterministically_and_preserves_source(self):
        fixture_path = SPIKE_DIR / "fixtures" / "查看既有-yaml-的入口-valid.json"
        with fixture_path.open(encoding="utf-8") as stream:
            expected_document = json.load(stream)
        source_before = fixture_path.read_bytes()

        first = load_project(fixture_path)
        second = load_project(fixture_path)

        self.assertTrue(first.valid)
        self.assertEqual((), first.diagnostics)
        self.assertEqual(expected_document, first.document)
        self.assertEqual(
            ["slice.web-checkout", "slice.mobile-checkout"],
            [record["id"] for record in first.document["slices"]],
        )
        self.assertEqual(first, second)
        self.assertEqual(source_before, fixture_path.read_bytes())

    def test_invalid_fixture_has_precise_actionable_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "查看既有-yaml-的入口-invalid.json"
        with fixture_path.open(encoding="utf-8") as stream:
            expected_document = json.load(stream)
        source_before = fixture_path.read_bytes()

        result = load_project(fixture_path)

        expected_diagnostic = Diagnostic(
            code="missing-reference",
            path="operations[0].input_ids[0]",
            message=(
                "missing data node ID 'data.missing' referenced by 'op.submit-order'"
            ),
            source=str(fixture_path),
        )
        self.assertFalse(result.valid)
        self.assertEqual(expected_document, result.document)
        self.assertEqual((expected_diagnostic,), result.diagnostics)
        self.assertEqual(
            (None, None),
            (result.diagnostics[0].line, result.diagnostics[0].column),
        )
        self.assertEqual(
            f"{fixture_path}: operations[0].input_ids[0]: missing-reference: "
            "missing data node ID 'data.missing' referenced by 'op.submit-order'",
            str(result.diagnostics[0]),
        )
        self.assertEqual(result, load_project(fixture_path))
        self.assertEqual(source_before, fixture_path.read_bytes())

    def test_empty_reference_boundary_has_precise_diagnostic(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "查看既有-yaml-的入口-boundary-empty-reference.json"
        )
        with fixture_path.open(encoding="utf-8") as stream:
            expected_document = json.load(stream)
        source_before = fixture_path.read_bytes()

        result = load_project(fixture_path)

        expected_diagnostic = Diagnostic(
            code="invalid-reference",
            path="operations[0].input_ids[0]",
            message="data node reference must be a non-empty string ID",
            source=str(fixture_path),
        )
        self.assertFalse(result.valid)
        self.assertEqual(expected_document, result.document)
        self.assertEqual((expected_diagnostic,), result.diagnostics)
        self.assertEqual(source_before, fixture_path.read_bytes())

    def test_slice_line_limit_allows_fifty_and_rejects_fifty_one(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "查看既有-yaml-的入口-boundary-slice-lines.json"
        )
        with fixture_path.open(encoding="utf-8") as stream:
            document = json.load(stream)
        original = copy.deepcopy(document)
        self.assertEqual(
            [50, 51],
            [record["line_count"] for record in document["slices"]],
        )

        result = load_project(fixture_path)

        expected_diagnostic = Diagnostic(
            code="slice-too-large",
            path="slices[1].line_count",
            message=(
                "slice has 51 lines; maximum is 50 for slice 'slice.mobile-checkout'"
            ),
            source=str(fixture_path),
        )
        self.assertFalse(result.valid)
        self.assertEqual((expected_diagnostic,), result.diagnostics)
        self.assertEqual(original, result.document)
        self.assertEqual((), validate_project(document, max_slice_lines=51))
        self.assertEqual(original, document)

    def test_multiple_diagnostics_have_stable_sorted_order(self):
        document = {
            "slices": [
                {"id": "slice.zeta", "operation_ids": ["op.missing-z"]},
                {"id": "slice.alpha", "operation_ids": ["op.missing-a"]},
            ],
            "operations": [
                {
                    "id": "op.shared",
                    "input_ids": ["data.missing"],
                    "output_ids": {},
                },
                {"id": "op.shared", "input_ids": [""], "output_ids": []},
            ],
            "data_nodes": [],
        }
        reordered_document = json.loads(json.dumps(document, sort_keys=True))
        expected = (
            Diagnostic(
                code="missing-reference",
                path="operations[0].input_ids[0]",
                message=(
                    "missing data node ID 'data.missing' referenced by 'op.shared'"
                ),
            ),
            Diagnostic(
                code="invalid-schema",
                path="operations[0].output_ids",
                message="output_ids must be a list",
            ),
            Diagnostic(
                code="duplicate-id",
                path="operations[1].id",
                message=(
                    "duplicate ID 'op.shared'; first defined at operations[0].id"
                ),
            ),
            Diagnostic(
                code="invalid-reference",
                path="operations[1].input_ids[0]",
                message="data node reference must be a non-empty string ID",
            ),
            Diagnostic(
                code="missing-reference",
                path="slices[0].operation_ids[0]",
                message=(
                    "missing operation ID 'op.missing-z' referenced by 'slice.zeta'"
                ),
            ),
            Diagnostic(
                code="missing-reference",
                path="slices[1].operation_ids[0]",
                message=(
                    "missing operation ID 'op.missing-a' referenced by 'slice.alpha'"
                ),
            ),
        )

        self.assertEqual(expected, validate_project(document))
        self.assertEqual(expected, validate_project(reordered_document))

    def test_schema_and_id_diagnostics_have_precise_codes_and_locations(self):
        self.assertEqual(
            (
                Diagnostic(
                    code="invalid-schema",
                    path="$",
                    message="top level must be a mapping",
                ),
            ),
            validate_project(None),
        )

        document = {
            "operations": [None, {"id": None}, {"id": 7}],
            "data_nodes": {},
        }
        expected = (
            Diagnostic(
                code="invalid-schema",
                path="data_nodes",
                message="data_nodes must be a list",
            ),
            Diagnostic(
                code="invalid-schema",
                path="operations[0]",
                message="record must be a mapping",
            ),
            Diagnostic(
                code="missing-id",
                path="operations[1].id",
                message="record operations[1] requires a non-empty string ID",
            ),
            Diagnostic(
                code="invalid-id",
                path="operations[2].id",
                message="ID must be a string",
            ),
            Diagnostic(
                code="invalid-schema",
                path="slices",
                message="slices must be a list",
            ),
        )

        self.assertEqual(expected, validate_project(document))


if __name__ == "__main__":
    unittest.main()
