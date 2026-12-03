import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_04_repository_boundary import classify_mixed_separator_repository_path
from 混合斜杠规范化 import normalize_mixed_separators

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "topic-04-repository-boundary.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    FIXTURE = json.load(fixture_file)

REPOSITORY_ROOT = FIXTURE["repository_root"]
CASES = FIXTURE["cases"]


class Topic04RepositoryBoundaryTests(unittest.TestCase):
    def test_named_cases_have_clear_allow_and_reject_decisions(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    case["expected"],
                    classify_mixed_separator_repository_path(
                        REPOSITORY_ROOT, case["candidate"]
                    ),
                )

    def test_mixed_and_normalized_spellings_have_identical_results(self):
        for case in CASES:
            normalized_candidate = normalize_mixed_separators(case["candidate"])
            with self.subTest(case_id=case["id"]):
                self.assertIn("/", case["candidate"])
                self.assertIn("\\", case["candidate"])
                self.assertEqual(
                    classify_mixed_separator_repository_path(
                        REPOSITORY_ROOT, normalized_candidate
                    ),
                    classify_mixed_separator_repository_path(
                        REPOSITORY_ROOT, case["candidate"]
                    ),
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
            classify_mixed_separator_repository_path(
                REPOSITORY_ROOT, case["candidate"]
            ),
        )


if __name__ == "__main__":
    unittest.main()
