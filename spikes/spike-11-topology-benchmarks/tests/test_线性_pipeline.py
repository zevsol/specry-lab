import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 线性_pipeline import run_pipeline


class LinearPipelineTest(unittest.TestCase):
    def test_valid_fixture_contract_and_determinism(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        actual = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual(actual, run_pipeline(fixture["raw"], fixture["stages"]))

    def test_invalid_fixture_reports_precise_diagnostic(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        actual = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], actual)
        diagnostic = actual["diagnostics"][0]
        self.assertEqual("LINEAR_PIPELINE_MISSING_INPUT", diagnostic["code"])
        self.assertEqual("stages[1].inputs[0]", diagnostic["path"])
        self.assertEqual(actual["error"], diagnostic["message"])

    def test_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        fixture["stages"][1]["inputs"][0] = "z_missing"
        fixture["stages"][2]["inputs"][0] = "a_missing"

        first = run_pipeline(fixture["raw"], fixture["stages"])
        second = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(
            [
                {
                    "code": "LINEAR_PIPELINE_MISSING_INPUT",
                    "path": "stages[1].inputs[0]",
                    "message": "stages[1].inputs[0] 引用了未提供的键 z_missing；它不等于 raw，也不是任何前序阶段的输出",
                },
                {
                    "code": "LINEAR_PIPELINE_MISSING_INPUT",
                    "path": "stages[2].inputs[0]",
                    "message": "stages[2].inputs[0] 引用了未提供的键 a_missing；它不等于 raw，也不是任何前序阶段的输出",
                },
            ],
            first["diagnostics"],
        )
        self.assertEqual(first, second)
        self.assertEqual(first["diagnostics"][0]["message"], first["error"])

    def test_empty_raw_boundary_is_preserved_and_appended(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-boundary-empty.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        actual = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual("", actual["trajectory"][0]["inputs"]["raw"])
        self.assertEqual("A", actual["trajectory"][0]["outputs"]["a"])

    def test_unicode_boundary_is_preserved_exactly(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-boundary-unicode.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        actual = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual("你好🙂", actual["trajectory"][0]["inputs"]["raw"])
        self.assertEqual("你好🙂→世界", actual["final_state"]["结果"])


if __name__ == "__main__":
    unittest.main()
