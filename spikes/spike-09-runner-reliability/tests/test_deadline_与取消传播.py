import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
deadline_cancellation = importlib.import_module("deadline_与取消传播")


class DeadlineCancellationPropagationTests(unittest.TestCase):
    def test_pre_deadline_cancellation_propagates_and_commits_once(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "deadline-与取消传播-valid.json"
        )
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = deadline_cancellation.process_cancellation(fixture["input"])

        self.assertEqual(fixture["expected"], actual)

    def test_cancel_at_deadline_returns_exact_diagnostic(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "deadline-与取消传播-invalid.json"
        )
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = deadline_cancellation.process_cancellation(fixture["input"])

        self.assertEqual(
            {
                "run_id": "SYNTH-DEADLINE-CANCEL-002",
                "outcome": None,
                "terminal_history": [],
                "cancellation": None,
                "diagnostics": [
                    {
                        "code": (
                            "DEADLINE_CANCELLATION_CANCEL_NOT_BEFORE_DEADLINE"
                        ),
                        "path": "input.cancel_at",
                        "message": (
                            "cancel_at must satisfy 0 <= cancel_at < deadline; "
                            "got cancel_at=5, deadline=5"
                        ),
                    }
                ],
            },
            actual,
        )
        self.assertEqual(
            fixture["expected_rejection"]["field"],
            actual["diagnostics"][0]["path"],
        )

    def test_multiple_diagnostics_have_exact_stable_order(self):
        request = {
            "run_id": "",
            "deadline": "5",
            "cancel_at": None,
            "cleanup": "pending",
        }
        expected = {
            "run_id": "",
            "outcome": None,
            "terminal_history": [],
            "cancellation": None,
            "diagnostics": [
                {
                    "code": "DEADLINE_CANCELLATION_INVALID_CANCEL_AT",
                    "path": "input.cancel_at",
                    "message": "cancel_at must be an integer",
                },
                {
                    "code": "DEADLINE_CANCELLATION_UNKNOWN_CLEANUP",
                    "path": "input.cleanup",
                    "message": "unknown cleanup 'pending'; expected: terminated",
                },
                {
                    "code": "DEADLINE_CANCELLATION_INVALID_DEADLINE",
                    "path": "input.deadline",
                    "message": "deadline must be an integer",
                },
                {
                    "code": "DEADLINE_CANCELLATION_INVALID_RUN_ID",
                    "path": "input.run_id",
                    "message": "run_id must be a non-empty string",
                },
            ],
        }

        first = deadline_cancellation.process_cancellation(request)
        replay = deadline_cancellation.process_cancellation(
            dict(reversed(list(request.items())))
        )

        self.assertEqual(expected, first)
        self.assertEqual(first, replay)
        self.assertEqual(
            sorted(
                first["diagnostics"],
                key=lambda diagnostic: (
                    diagnostic["path"],
                    diagnostic["code"],
                    diagnostic["message"],
                ),
            ),
            first["diagnostics"],
        )


if __name__ == "__main__":
    unittest.main()
