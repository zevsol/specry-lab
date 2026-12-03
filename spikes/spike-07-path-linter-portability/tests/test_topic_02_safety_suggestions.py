import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_02_repository_boundary import classify_windows_repository_path
from topic_02_safety_suggestions import (
    classify_windows_repository_path_with_suggestion,
)

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "topic-02-safety-suggestions.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    FIXTURE = json.load(fixture_file)

REPOSITORY_ROOT = FIXTURE["repository_root"]
CASES = FIXTURE["cases"]


class Topic02SafetySuggestionTests(unittest.TestCase):
    def test_rejected_paths_keep_their_decision_and_offer_only_manual_advice(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    case["expected"],
                    classify_windows_repository_path_with_suggestion(
                        REPOSITORY_ROOT, case["candidate"]
                    ),
                )

    def test_safe_looking_rewrites_are_not_emitted_for_rejected_paths(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                unsafe_rewrite = case["unsafe_rewrite"]
                self.assertEqual(
                    "allow",
                    classify_windows_repository_path(
                        REPOSITORY_ROOT, unsafe_rewrite
                    )["decision"],
                )

                result = classify_windows_repository_path_with_suggestion(
                    REPOSITORY_ROOT, case["candidate"]
                )
                self.assertEqual("reject", result["decision"])
                self.assertEqual("manual", result["suggestion"]["kind"])
                self.assertIsNone(result["suggestion"]["replacement_path"])
                self.assertNotIn(
                    unsafe_rewrite,
                    json.dumps(result, ensure_ascii=False, sort_keys=True),
                )


if __name__ == "__main__":
    unittest.main()
