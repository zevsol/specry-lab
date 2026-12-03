import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
idempotency_request_key = importlib.import_module("幂等请求键")


class IdempotencyRequestKeyTests(unittest.TestCase):
    def test_valid_replay_matches_fixture(self):
        fixture_path = SPIKE_DIR / "fixtures" / "幂等请求键-valid.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = idempotency_request_key.process_requests(fixture["input"])

        self.assertEqual(fixture["expected"], actual)

    def test_conflicting_request_returns_exact_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "幂等请求键-invalid.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = idempotency_request_key.process_requests(fixture["input"])

        self.assertEqual(
            {
                "fixture_id": "SYNTH-IDEMPOTENCY-CONFLICT-V1",
                "results": [],
                "execution_count": 0,
                "diagnostics": [
                    {
                        "code": "IDEMPOTENCY_KEY_CONFLICT",
                        "path": "input.requests[1].request_id",
                        "message": (
                            "request_id differs for idempotency key "
                            "'synth-idempotency-conflict-01'; "
                            "first occurrence at input.requests[0]"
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

    def test_multiple_conflicts_have_exact_stable_order(self):
        def request(request_id, key):
            return {
                "request_id": request_id,
                "run_id": "SYNTH-IDEMPOTENCY-RUN-ORDER",
                "idempotency_key": key,
                "attempt": 1,
                "planned_outcome": "succeeded",
            }

        request_data = {
            "fixture_id": "SYNTH-IDEMPOTENCY-CONFLICT-ORDER-V1",
            "requests": [
                request("SYNTH-IDEMPOTENCY-REQUEST-B-01", "synth-key-b"),
                request("SYNTH-IDEMPOTENCY-REQUEST-A-01", "synth-key-a"),
                request("SYNTH-IDEMPOTENCY-REQUEST-B-02", "synth-key-b"),
                request("SYNTH-IDEMPOTENCY-REQUEST-A-02", "synth-key-a"),
            ],
        }
        expected = {
            "fixture_id": "SYNTH-IDEMPOTENCY-CONFLICT-ORDER-V1",
            "results": [],
            "execution_count": 0,
            "diagnostics": [
                {
                    "code": "IDEMPOTENCY_KEY_CONFLICT",
                    "path": "input.requests[2].request_id",
                    "message": (
                        "request_id differs for idempotency key 'synth-key-b'; "
                        "first occurrence at input.requests[0]"
                    ),
                },
                {
                    "code": "IDEMPOTENCY_KEY_CONFLICT",
                    "path": "input.requests[3].request_id",
                    "message": (
                        "request_id differs for idempotency key 'synth-key-a'; "
                        "first occurrence at input.requests[1]"
                    ),
                },
            ],
        }

        first = idempotency_request_key.process_requests(request_data)
        replay = idempotency_request_key.process_requests(
            {
                "requests": [
                    dict(reversed(list(item.items())))
                    for item in request_data["requests"]
                ],
                "fixture_id": request_data["fixture_id"],
            }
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
