import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import normalize_text


class NormalizeTextTests(unittest.TestCase):
    def test_normalizes_synthetic_text(self):
        response = normalize_text({"text": "  alpha\n  beta\t"})

        self.assertEqual(
            response,
            {
                "ok": True,
                "result": {
                    "normalized_text": "alpha beta",
                    "character_count": 10,
                },
            },
        )

    def test_accepts_empty_text(self):
        response = normalize_text({"text": " \n\t "})

        self.assertEqual(
            response,
            {
                "ok": True,
                "result": {"normalized_text": "", "character_count": 0},
            },
        )

    def test_returns_structured_validation_error(self):
        response = normalize_text({"text": 42})

        self.assertEqual(
            response,
            {
                "ok": False,
                "error": {
                    "code": "invalid_input",
                    "issues": [
                        {
                            "path": "$.text",
                            "code": "invalid_type",
                            "message": "Expected text to be a string.",
                        }
                    ],
                },
            },
        )


if __name__ == "__main__":
    unittest.main()
