import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
matrix = importlib.import_module("数据格式选择矩阵")


class DataFormatSelectionMatrixTests(unittest.TestCase):
    def test_valid_fixture_sorts_formats_and_preserves_fields(self):
        fixture_path = SPIKE_DIR / "fixtures" / "数据格式选择矩阵-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {
            "formats": [
                {
                    "format_id": "json",
                    "source_path": (
                        "spikes/spike-03-decomposer-contract/fixtures/valid/"
                        "multi-phase.json"
                    ),
                    "input_contract": (
                        "Idea、Architecture、Flow、Task 的合成 JSON 及显式引用"
                    ),
                    "output_contract": "结构和引用诊断，并保留决定与未决状态",
                },
                {
                    "format_id": "yaml",
                    "source_path": (
                        "spikes/spike-01-yaml-projector/fixtures/"
                        "shared-operation.yaml"
                    ),
                    "input_contract": (
                        "含 operations、data_nodes、slices 和显式 ID 引用的合成 YAML"
                    ),
                    "output_contract": "操作树、数据流、影响查询及可定位诊断",
                },
            ],
            "diagnostics": [],
        }

        actual = matrix.build_matrix(document)

        self.assertEqual(actual, expected)

    def test_invalid_fixture_returns_precise_locatable_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "数据格式选择矩阵-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {
            "formats": [],
            "diagnostics": [
                {
                    "code": "empty_required_field",
                    "location": "formats[0].source_path",
                    "message": (
                        "formats[0].source_path: "
                        "required field must not be empty."
                    ),
                }
            ],
        }

        self.assertEqual(matrix.build_matrix(document), expected)

    def test_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_DIR / "fixtures" / "数据格式选择矩阵-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        duplicate_id = document["formats"][0]["format_id"]
        document["formats"][1]["format_id"] = duplicate_id
        empty_source_entry = dict(document["formats"][0])
        empty_source_entry["format_id"] = "toml"
        empty_source_entry["source_path"] = ""
        document["formats"].append(empty_source_entry)

        expected = {
            "formats": [],
            "diagnostics": [
                {
                    "code": "duplicate_format_id",
                    "location": "formats[1].format_id",
                    "message": (
                        "formats[1].format_id: duplicate format_id 'yaml'; "
                        "first declared at formats[0].format_id."
                    ),
                },
                {
                    "code": "empty_required_field",
                    "location": "formats[2].source_path",
                    "message": (
                        "formats[2].source_path: "
                        "required field must not be empty."
                    ),
                },
            ],
        }

        first_result = matrix.build_matrix(document)
        second_result = matrix.build_matrix(document)

        self.assertEqual(first_result, expected)
        self.assertEqual(second_result, expected)


if __name__ == "__main__":
    unittest.main()
