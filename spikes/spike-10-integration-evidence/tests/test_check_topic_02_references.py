import importlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
checker = importlib.import_module("check_topic_02_references")


class Topic02ReferenceIntegrityTests(unittest.TestCase):
    def make_repository(self, content):
        temporary_directory = tempfile.TemporaryDirectory(dir=SPIKE_DIR / "tests")
        self.addCleanup(temporary_directory.cleanup)
        repo_root = Path(temporary_directory.name)
        (repo_root / "docs").mkdir()
        (repo_root / "docs" / "topic.md").write_text(content, encoding="utf-8")
        (repo_root / "docs" / "source.md").write_text(
            "synthetic evidence\n", encoding="utf-8"
        )
        return repo_root

    def test_existing_repository_path_with_line_locator_passes(self):
        repo_root = self.make_repository("来源：`docs/source.md:1`\n")

        report = checker.check_documents(repo_root, ["docs/topic.md"])

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["diagnostics"], [])
        self.assertEqual(report["summary"]["repository_path_count"], 1)
        self.assertEqual(
            report["repository_references"],
            [{"path": "docs/source.md", "locations": ["docs/topic.md:1"]}],
        )

    def test_missing_repository_path_has_stable_diagnostic(self):
        repo_root = self.make_repository("来源：`docs/missing.md:20-30`\n")

        report = checker.check_documents(repo_root, ["docs/topic.md"])

        self.assertEqual(report["status"], "fail")
        self.assertEqual(
            report["diagnostics"],
            [
                {
                    "code": "missing_repository_path",
                    "location": "docs/topic.md:1",
                    "path": "docs/missing.md",
                    "message": (
                        "Repository reference does not exist: docs/missing.md"
                    ),
                }
            ],
        )

    def test_expected_missing_synthetic_counterexample_is_separate(self):
        missing_path = "docs/__synthetic_missing__.md"
        repo_root = self.make_repository(
            f"事实：`docs/source.md:1`\n反例：`{missing_path}`\n"
        )

        report = checker.check_documents(
            repo_root,
            ["docs/topic.md"],
            expected_missing=frozenset({missing_path}),
        )

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["summary"]["repository_path_count"], 1)
        self.assertEqual(
            report["summary"]["expected_missing_synthetic_path_count"], 1
        )
        self.assertEqual(
            report["expected_missing_synthetic_references"],
            [{"path": missing_path, "locations": ["docs/topic.md:2"]}],
        )

    def test_external_link_is_rejected_as_evidence_without_fetching(self):
        repo_root = self.make_repository(
            "外部事实：[example](https://example.invalid/evidence)\n"
        )

        report = checker.check_documents(repo_root, ["docs/topic.md"])

        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["summary"]["external_link_count"], 1)
        self.assertEqual(
            [diagnostic["code"] for diagnostic in report["diagnostics"]],
            ["external_link_in_evidence"],
        )

    def test_missing_topic_document_has_stable_diagnostic(self):
        repo_root = self.make_repository("来源：`docs/source.md`\n")

        report = checker.check_documents(repo_root, ["docs/absent.md"])

        self.assertEqual(report["status"], "fail")
        self.assertEqual(
            report["diagnostics"],
            [
                {
                    "code": "missing_topic_document",
                    "location": "docs/absent.md",
                    "path": "docs/absent.md",
                    "message": "Topic document does not exist: docs/absent.md",
                }
            ],
        )

    def test_repository_path_cannot_escape_root(self):
        repo_root = self.make_repository("越界：`docs/../../outside.md`\n")

        report = checker.check_documents(repo_root, ["docs/topic.md"])

        self.assertEqual(report["status"], "fail")
        self.assertEqual(
            [diagnostic["code"] for diagnostic in report["diagnostics"]],
            ["repository_path_outside_root"],
        )

    def test_expected_missing_counterexample_must_remain_missing(self):
        missing_path = "docs/__synthetic_missing__.md"
        repo_root = self.make_repository(f"反例：`{missing_path}`\n")
        (repo_root / missing_path).write_text("unexpected\n", encoding="utf-8")

        report = checker.check_documents(
            repo_root,
            ["docs/topic.md"],
            expected_missing=frozenset({missing_path}),
        )

        self.assertEqual(report["status"], "fail")
        self.assertEqual(
            [diagnostic["code"] for diagnostic in report["diagnostics"]],
            ["expected_missing_synthetic_path_exists"],
        )

    def test_current_topic_documents_and_cli_pass_deterministically(self):
        command = [
            sys.executable,
            str(SPIKE_DIR / "src" / "check_topic_02_references.py"),
        ]

        first = subprocess.run(command, capture_output=True, text=True)
        second = subprocess.run(command, capture_output=True, text=True)

        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertEqual(first.stdout, second.stdout)
        report = json.loads(first.stdout)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["diagnostics"], [])
        self.assertEqual(report["summary"]["missing_repository_path_count"], 0)
        self.assertEqual(report["summary"]["external_link_count"], 0)
        self.assertEqual(
            report["summary"]["expected_missing_synthetic_path_count"], 2
        )
        self.assertEqual(
            report["summary"]["existing_repository_path_count"],
            report["summary"]["repository_path_count"],
        )


if __name__ == "__main__":
    unittest.main()
