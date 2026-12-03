import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
runner_state_transition = importlib.import_module("runner_状态转换表")


class RunnerStateTransitionTests(unittest.TestCase):
    def test_valid_success_transition_matches_fixture(self):
        fixture_path = SPIKE_DIR / "fixtures" / "runner-状态转换表-valid.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = runner_state_transition.transition(fixture["input"])

        self.assertEqual(fixture["expected"], actual)

    def test_unknown_event_returns_exact_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "runner-状态转换表-invalid.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = runner_state_transition.transition(fixture["input"])

        self.assertEqual(
            {
                "accepted": False,
                "run_id": "SYNTH-RUN-002",
                "from_state": "running",
                "event": "restart",
                "to_state": "running",
                "diagnostics": [
                    {
                        "code": "RUNNER_UNKNOWN_EVENT",
                        "path": "input.event",
                        "message": (
                            "unknown event 'restart'; expected one of: "
                            "cancel, dispatch, fail, succeed, timeout"
                        ),
                    }
                ],
            },
            actual,
        )

    def test_invalid_transition_preserves_terminal_state(self):
        actual = runner_state_transition.transition(
            {
                "run_id": "SYNTH-RUN-003",
                "from_state": "succeeded",
                "event": "cancel",
            }
        )

        self.assertEqual(
            {
                "accepted": False,
                "run_id": "SYNTH-RUN-003",
                "from_state": "succeeded",
                "event": "cancel",
                "to_state": "succeeded",
                "diagnostics": [
                    {
                        "code": "RUNNER_INVALID_TRANSITION",
                        "path": "input.event",
                        "message": "event 'cancel' is not allowed from state 'succeeded'",
                    }
                ],
            },
            actual,
        )

    def test_empty_run_id_returns_exact_diagnostic(self):
        actual = runner_state_transition.transition(
            {
                "run_id": "",
                "from_state": "queued",
                "event": "dispatch",
            }
        )

        self.assertEqual(
            {
                "accepted": False,
                "run_id": "",
                "from_state": "queued",
                "event": "dispatch",
                "to_state": "queued",
                "diagnostics": [
                    {
                        "code": "RUNNER_INVALID_RUN_ID",
                        "path": "input.run_id",
                        "message": "run_id must be a non-empty string",
                    }
                ],
            },
            actual,
        )

    def test_unicode_run_id_is_preserved(self):
        run_id = "合成运行-α"

        actual = runner_state_transition.transition(
            {
                "run_id": run_id,
                "from_state": "queued",
                "event": "dispatch",
            }
        )

        self.assertEqual(
            {
                "accepted": True,
                "run_id": "合成运行-α",
                "from_state": "queued",
                "event": "dispatch",
                "to_state": "running",
                "is_terminal": False,
            },
            actual,
        )

    def test_multiple_diagnostics_have_exact_stable_order(self):
        request = {
            "event": "restart",
            "from_state": "paused",
            "run_id": "SYNTH-RUN-004",
        }
        expected = {
            "accepted": False,
            "run_id": "SYNTH-RUN-004",
            "from_state": "paused",
            "event": "restart",
            "to_state": "paused",
            "diagnostics": [
                {
                    "code": "RUNNER_UNKNOWN_EVENT",
                    "path": "input.event",
                    "message": (
                        "unknown event 'restart'; expected one of: "
                        "cancel, dispatch, fail, succeed, timeout"
                    ),
                },
                {
                    "code": "RUNNER_UNKNOWN_STATE",
                    "path": "input.from_state",
                    "message": (
                        "unknown state 'paused'; expected one of: "
                        "cancelled, failed, queued, running, succeeded, timed_out"
                    ),
                },
            ],
        }

        first = runner_state_transition.transition(request)
        replay = runner_state_transition.transition(
            dict(reversed(list(request.items())))
        )

        self.assertEqual(expected, first)
        self.assertEqual(first, replay)


if __name__ == "__main__":
    unittest.main()
