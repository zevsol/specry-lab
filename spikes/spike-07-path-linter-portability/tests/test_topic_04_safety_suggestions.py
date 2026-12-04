import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_04_repository_boundary import classify_mixed_separator_repository_path
from topic_04_safety_suggestions import (
    classify_mixed_separator_repository_path_with_suggestion,
)
from 混合斜杠规范化 import normalize_mixed_separators

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "topic-04-safety-suggestions.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    FIXTURE = json.load(fixture_file)

REPOSITORY_ROOT = FIXTURE["repository_root"]
CASES = FIXTURE["cases"]


class Topic04SafetySuggestionTests(unittest.TestCase):
    def test_rejected_paths_keep_their_decision_and_offer_only_manual_advice(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    case["expected"],
                    classify_mixed_separator_repository_path_with_suggestion(
                        REPOSITORY_ROOT, case["candidate"]
                    ),
                )

    def test_safe_looking_rewrites_are_not_emitted_for_rejected_paths(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                candidate = case["candidate"]
                unsafe_rewrite = case["unsafe_rewrite"]
                normalized_rewrite = normalize_mixed_separators(unsafe_rewrite)
                self.assertIn("/", candidate)
                self.assertIn("\\", candidate)
                self.assertIn("/", unsafe_rewrite)
                self.assertIn("\\", unsafe_rewrite)

                for spelling in (unsafe_rewrite, normalized_rewrite):
                    self.assertEqual(
                        "allow",
                        classify_mixed_separator_repository_path(
                            REPOSITORY_ROOT, spelling
                        )["decision"],
                    )

                result = classify_mixed_separator_repository_path_with_suggestion(
                    REPOSITORY_ROOT, candidate
                )
                self.assertEqual("reject", result["decision"])
                self.assertEqual(candidate, result["candidate"])
                self.assertEqual("manual", result["suggestion"]["kind"])
                self.assertIsNone(result["suggestion"]["replacement_path"])
                serialized_result = json.dumps(
                    result, ensure_ascii=False, sort_keys=True
                )
                self.assertNotIn(unsafe_rewrite, serialized_result)
                self.assertNotIn(normalized_rewrite, serialized_result)


if __name__ == "__main__":
    unittest.main()
