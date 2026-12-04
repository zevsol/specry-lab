import json
from pathlib import Path, PureWindowsPath
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_03_repository_boundary import classify_unc_repository_path

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "topic-03-repository-boundary.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    FIXTURE = json.load(fixture_file)

REPOSITORY_ROOT = FIXTURE["repository_root"]
CASES = FIXTURE["cases"]


class Topic03RepositoryBoundaryTests(unittest.TestCase):
    def test_named_cases_have_clear_allow_and_reject_decisions(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    case["expected"],
                    classify_unc_repository_path(REPOSITORY_ROOT, case["candidate"]),
                )

    def test_unc_root_preserves_server_share_anchor(self):
        root = PureWindowsPath(REPOSITORY_ROOT)

        self.assertEqual("\\\\server\\share\\", root.anchor)
        self.assertEqual(
            ("\\\\server\\share\\", "synthetic", "work", "repo"),
            root.parts,
        )

    def test_similar_prefix_sibling_is_rejected_despite_string_prefix(self):
        case = next(case for case in CASES if case["id"] == "reject-similar-prefix-sibling")

        self.assertTrue(case["candidate"].startswith(REPOSITORY_ROOT))
        self.assertEqual(
            {
                "decision": "reject",
                "reason": "outside_repository_root",
                "normalized_relative": None,
            },
            classify_unc_repository_path(REPOSITORY_ROOT, case["candidate"]),
        )


if __name__ == "__main__":
    unittest.main()
