import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_05_repository_boundary import classify_url_percent_escape_repository_path
from topic_05_safety_suggestions import (
    classify_url_percent_escape_repository_path_with_suggestion,
)
from url_percent_escape_解码策略 import decode_url_percent_escapes

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "topic-05-safety-suggestions.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    FIXTURE = json.load(fixture_file)

REPOSITORY_ROOT = FIXTURE["repository_root"]
CASES = FIXTURE["cases"]


class Topic05SafetySuggestionTests(unittest.TestCase):
    def test_rejected_paths_keep_their_decision_and_offer_only_manual_advice(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    case["expected"],
                    classify_url_percent_escape_repository_path_with_suggestion(
                        REPOSITORY_ROOT, case["candidate"]
                    ),
                )

    def test_safe_looking_rewrites_are_not_emitted_for_rejected_paths(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                candidate = case["candidate"]
                unsafe_rewrite = case["unsafe_rewrite"]
                decoded_candidate = decode_url_percent_escapes(candidate)
                decoded_rewrite = decode_url_percent_escapes(unsafe_rewrite)
                self.assertIn("%", candidate)
                self.assertNotEqual(candidate, decoded_candidate)
                self.assertIn("%", unsafe_rewrite)
                self.assertNotEqual(unsafe_rewrite, decoded_rewrite)

                self.assertEqual(
                    "reject",
                    classify_url_percent_escape_repository_path(
                        REPOSITORY_ROOT, decoded_candidate
                    )["decision"],
                )
                for spelling in (unsafe_rewrite, decoded_rewrite):
                    self.assertEqual(
                        "allow",
                        classify_url_percent_escape_repository_path(
                            REPOSITORY_ROOT, spelling
                        )["decision"],
                    )

                result = classify_url_percent_escape_repository_path_with_suggestion(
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
                self.assertNotIn(decoded_rewrite, serialized_result)


if __name__ == "__main__":
    unittest.main()
