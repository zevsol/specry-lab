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


if __name__ == "__main__":
    unittest.main()
