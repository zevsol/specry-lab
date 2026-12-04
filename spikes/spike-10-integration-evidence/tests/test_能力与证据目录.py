import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
catalog = importlib.import_module("能力与证据目录")


class CapabilityEvidenceCatalogTests(unittest.TestCase):
    def test_valid_fixture_sorts_capabilities_and_preserves_fields(self):
        fixture_path = SPIKE_DIR / "fixtures" / "能力与证据目录-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {
            "capabilities": [
                {
                    "capability_id": "spike-02.path-lint",
                    "source_path": "docs/research/spike-02-path-linter/findings.md",
                    "input_contract": "合成路径条目和显式规则配置",
                    "output_contract": "pass、reject、ambiguous 及可定位诊断",
                    "evidence_status": "observed",
                },
                {
                    "capability_id": "spike-04.normalize-text",
                    "source_path": "docs/research/spike-04-capability-runners/findings.md",
                    "input_contract": "包含 text 的纯数据对象",
                    "output_contract": "规范化文本、字符计数或 invalid_input",
                    "evidence_status": "observed",
                },
            ],
            "diagnostics": [],
        }

        actual = catalog.build_catalog(document)

        self.assertEqual(actual, expected)

    def test_invalid_fixture_returns_precise_locatable_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "能力与证据目录-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {
            "capabilities": [],
            "diagnostics": [
                {
                    "code": "empty_required_field",
                    "location": "capabilities[0].source_path",
                    "message": (
                        "capabilities[0].source_path: "
                        "required field must not be empty."
                    ),
                }
            ],
        }

        self.assertEqual(catalog.build_catalog(document), expected)

    def test_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_DIR / "fixtures" / "能力与证据目录-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        duplicate_id = document["capabilities"][0]["capability_id"]
        document["capabilities"][1]["capability_id"] = duplicate_id
        empty_source_entry = dict(document["capabilities"][0])
        empty_source_entry["capability_id"] = "spike-05.empty-source"
        empty_source_entry["source_path"] = ""
        document["capabilities"].append(empty_source_entry)

        expected = {
            "capabilities": [],
            "diagnostics": [
                {
                    "code": "duplicate_capability_id",
                    "location": "capabilities[1].capability_id",
                    "message": (
                        "capabilities[1].capability_id: duplicate capability_id "
                        "'spike-04.normalize-text'; first declared at "
                        "capabilities[0].capability_id."
                    ),
                },
                {
                    "code": "empty_required_field",
                    "location": "capabilities[2].source_path",
                    "message": (
                        "capabilities[2].source_path: "
                        "required field must not be empty."
                    ),
                },
            ],
        }

        first_result = catalog.build_catalog(document)
        second_result = catalog.build_catalog(document)

        self.assertEqual(first_result, expected)
        self.assertEqual(second_result, expected)

    def test_empty_capabilities_boundary_returns_empty_result(self):
        fixture_path = SPIKE_DIR / "fixtures" / "能力与证据目录-boundary-empty.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {"capabilities": [], "diagnostics": []}

        self.assertEqual(catalog.build_catalog(document), expected)

    def test_unicode_boundary_uses_code_point_order_without_normalization(self):
        fixture_path = SPIKE_DIR / "fixtures" / "能力与证据目录-boundary-unicode.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {
            "capabilities": [
                {
                    "capability_id": "spike.é",
                    "source_path": (
                        "docs/research/spike-10-integration-evidence/topics/"
                        "能力与证据目录.md"
                    ),
                    "input_contract": "组合序列 é 必须原样保留",
                    "output_contract": "原样保留 Unicode 字段",
                    "evidence_status": "proposed",
                },
                {
                    "capability_id": "spike.é",
                    "source_path": (
                        "docs/research/spike-10-integration-evidence/topics/"
                        "能力与证据目录.md"
                    ),
                    "input_contract": "预组字符 é 与组合序列保持区分",
                    "output_contract": "原样保留 Unicode 字段",
                    "evidence_status": "proposed",
                },
                {
                    "capability_id": "spike.😀",
                    "source_path": (
                        "docs/research/spike-10-integration-evidence/topics/"
                        "能力与证据目录.md"
                    ),
                    "input_contract": "补充平面字符 😀 参与码点排序",
                    "output_contract": "原样保留 Unicode 字段",
                    "evidence_status": "proposed",
                },
            ],
            "diagnostics": [],
        }

        self.assertEqual(catalog.build_catalog(document), expected)


if __name__ == "__main__":
    unittest.main()
