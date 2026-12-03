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

    def test_empty_idempotency_key_returns_exact_diagnostic(self):
        for empty_key in ("", None):
            with self.subTest(empty_key=empty_key):
                actual = idempotency_request_key.process_requests(
                    {
                        "fixture_id": "SYNTH-IDEMPOTENCY-EMPTY-KEY-V1",
                        "requests": [
                            {
                                "request_id": "SYNTH-IDEMPOTENCY-REQUEST-EMPTY",
                                "run_id": "SYNTH-IDEMPOTENCY-RUN-EMPTY",
                                "idempotency_key": empty_key,
                                "attempt": 1,
                                "planned_outcome": "succeeded",
                            }
                        ],
                    }
                )

                self.assertEqual(
                    {
                        "fixture_id": "SYNTH-IDEMPOTENCY-EMPTY-KEY-V1",
                        "results": [],
                        "execution_count": 0,
                        "diagnostics": [
                            {
                                "code": "IDEMPOTENCY_KEY_INVALID",
                                "path": "input.requests[0].idempotency_key",
                                "message": (
                                    "idempotency_key must be a non-empty string"
                                ),
                            }
                        ],
                    },
                    actual,
                )

    def test_idempotency_key_length_limit_is_enforced(self):
        at_limit = "k" * 128
        over_limit = "k" * 129
        self.assertEqual(128, len(at_limit))
        self.assertEqual(129, len(over_limit))

        accepted = idempotency_request_key.process_requests(
            {
                "fixture_id": "SYNTH-IDEMPOTENCY-KEY-LIMIT-V1",
                "requests": [
                    {
                        "request_id": "SYNTH-IDEMPOTENCY-REQUEST-LIMIT",
                        "run_id": "SYNTH-IDEMPOTENCY-RUN-LIMIT",
                        "idempotency_key": at_limit,
                        "attempt": 1,
                        "planned_outcome": "succeeded",
                    }
                ],
            }
        )
        rejected = idempotency_request_key.process_requests(
            {
                "fixture_id": "SYNTH-IDEMPOTENCY-KEY-OVER-LIMIT-V1",
                "requests": [
                    {
                        "request_id": "SYNTH-IDEMPOTENCY-REQUEST-OVER-LIMIT",
                        "run_id": "SYNTH-IDEMPOTENCY-RUN-OVER-LIMIT",
                        "idempotency_key": over_limit,
                        "attempt": 1,
                        "planned_outcome": "succeeded",
                    }
                ],
            }
        )

        self.assertEqual(1, accepted["execution_count"])
        self.assertEqual("executed", accepted["results"][0]["disposition"])
        self.assertEqual(
            at_limit,
            accepted["results"][0]["response"]["result"]["idempotency_key"],
        )
        self.assertEqual(
            {
                "fixture_id": "SYNTH-IDEMPOTENCY-KEY-OVER-LIMIT-V1",
                "results": [],
                "execution_count": 0,
                "diagnostics": [
                    {
                        "code": "IDEMPOTENCY_KEY_TOO_LONG",
                        "path": "input.requests[0].idempotency_key",
                        "message": (
                            "idempotency_key must contain at most 128 characters"
                        ),
                    }
                ],
            },
            rejected,
        )

    def test_unicode_idempotency_key_is_preserved_and_replayed(self):
        key = "合成幂等键-α-🙂"
        item = {
            "request_id": "SYNTH-IDEMPOTENCY-REQUEST-UNICODE",
            "run_id": "SYNTH-IDEMPOTENCY-RUN-UNICODE",
            "idempotency_key": key,
            "attempt": 1,
            "planned_outcome": "succeeded",
        }

        actual = idempotency_request_key.process_requests(
            {
                "fixture_id": "SYNTH-IDEMPOTENCY-UNICODE-V1",
                "requests": [item, item.copy()],
            }
        )

        self.assertEqual(1, actual["execution_count"])
        self.assertEqual(
            ["executed", "replayed"],
            [result["disposition"] for result in actual["results"]],
        )
        self.assertEqual(
            key,
            actual["results"][0]["response"]["result"]["idempotency_key"],
        )
        self.assertEqual(
            actual["results"][0]["response"],
            actual["results"][1]["response"],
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
