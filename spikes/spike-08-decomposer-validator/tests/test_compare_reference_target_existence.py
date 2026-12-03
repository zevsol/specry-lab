import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from compare_reference_target_existence import compare_strategies


class ReferenceTargetStrategyComparisonTests(unittest.TestCase):
    def test_same_fixed_cases_are_used_without_input_mutation(self):
        rows = compare_strategies()

        self.assertEqual(
            [
                "fixtures/引用目标存在性-valid.json",
                "fixtures/引用目标存在性-invalid.json",
                "fixtures/引用目标存在性-boundary-null.json",
                "fixtures/引用目标存在性-boundary-empty.json",
                "fixtures/引用目标存在性-boundary-unicode.json",
                "inline:cross-stage-target",
                "inline:mixed-cross-stage-and-missing",
            ],
            [row["case"] for row in rows],
        )
        for row in rows:
            self.assertEqual(
                {"case", "stage_scoped_targets", "document_wide_targets"},
                set(row),
            )
            self.assertTrue(row["stage_scoped_targets"]["unchanged"])
            self.assertTrue(row["document_wide_targets"]["unchanged"])

    def test_existing_fixtures_have_identical_exact_diagnostics(self):
        rows = {row["case"]: row for row in compare_strategies()}
        expected = {
            "fixtures/引用目标存在性-valid.json": [],
            "fixtures/引用目标存在性-invalid.json": [
                {
                    "code": "dangling_reference",
                    "path": "/architecture/0/ideaRefs/0",
                    "message": (
                        "架构记录 'architecture.synthetic.refs' 的来源想法 "
                        "'idea.synthetic.missing' 不存在。"
                    ),
                }
            ],
            "fixtures/引用目标存在性-boundary-null.json": [
                {
                    "code": "invalid_reference",
                    "path": "/architecture/0/ideaRefs/0",
                    "message": (
                        "架构记录 'architecture.synthetic.refs' 的来源想法"
                        "必须是非空字符串 ID。"
                    ),
                }
            ],
            "fixtures/引用目标存在性-boundary-empty.json": [
                {
                    "code": "invalid_reference",
                    "path": "/flows/0/architectureRefs/0",
                    "message": "流程 'flow.synthetic.refs' 的架构引用必须是非空字符串 ID。",
                }
            ],
            "fixtures/引用目标存在性-boundary-unicode.json": [
                {
                    "code": "dangling_reference",
                    "path": "/architecture/0/ideaRefs/1",
                    "message": (
                        "架构记录 'architecture.synthetic.refs' 的来源想法 "
                        "'idea.e\u0301.雪.🧪' 不存在。"
                    ),
                }
            ],
        }

        for case, expected_diagnostics in expected.items():
            with self.subTest(case=case):
                row = rows[case]
                self.assertEqual(
                    expected_diagnostics,
                    row["stage_scoped_targets"]["diagnostics"],
                )
                self.assertEqual(
                    expected_diagnostics,
                    row["document_wide_targets"]["diagnostics"],
                )

    def test_cross_stage_target_distinguishes_lookup_scope(self):
        rows = {row["case"]: row for row in compare_strategies()}
        row = rows["inline:cross-stage-target"]

        self.assertEqual(
            [
                {
                    "code": "dangling_reference",
                    "path": "/architecture/0/ideaRefs/0",
                    "message": (
                        "架构记录 'architecture.synthetic.refs' 的来源想法 "
                        "'flow.synthetic.refs' 不存在。"
                    ),
                }
            ],
            row["stage_scoped_targets"]["diagnostics"],
        )
        self.assertEqual([], row["document_wide_targets"]["diagnostics"])

    def test_wide_lookup_still_rejects_target_missing_everywhere(self):
        rows = {row["case"]: row for row in compare_strategies()}
        row = rows["inline:mixed-cross-stage-and-missing"]
        missing_flow = {
            "code": "dangling_reference",
            "path": "/tasks/0/flowRefs/1",
            "message": (
                "任务 'task.synthetic.refs' 的流程引用 "
                "'flow.synthetic.missing' 不存在。"
            ),
        }

        self.assertEqual(
            [
                {
                    "code": "dangling_reference",
                    "path": "/tasks/0/flowRefs/0",
                    "message": (
                        "任务 'task.synthetic.refs' 的流程引用 "
                        "'idea.synthetic.refs' 不存在。"
                    ),
                },
                missing_flow,
            ],
            row["stage_scoped_targets"]["diagnostics"],
        )
        self.assertEqual(
            [missing_flow], row["document_wide_targets"]["diagnostics"]
        )

    def test_documented_cli_replays_identical_jsonl(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "src" / "compare_reference_target_existence.py"),
        ]

        first = subprocess.run(
            command,
            cwd=SPIKE_DIR.parents[1],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        second = subprocess.run(
            command,
            cwd=SPIKE_DIR.parents[1],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )

        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual("", first.stderr)
        self.assertEqual(7, len(first.stdout.splitlines()))
        self.assertEqual(
            compare_strategies(),
            [json.loads(line) for line in first.stdout.splitlines()],
        )


if __name__ == "__main__":
    unittest.main()
