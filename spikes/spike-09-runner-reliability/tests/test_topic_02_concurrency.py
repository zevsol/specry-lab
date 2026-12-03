from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import sys
import threading
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
from topic_02_concurrency import ConcurrentTopic02Runner


def synthetic_request(label, deadline=10, duration_ticks=1):
    return {
        "request_id": f"SYNTH-T02-REQUEST-{label}",
        "run_id": f"SYNTH-T02-RUN-{label}",
        "idempotency_key": f"synth-t02-idempotency-{label}",
        "deadline": deadline,
        "duration_ticks": duration_ticks,
    }


class Topic02ConcurrencyTests(unittest.TestCase):
    def setUp(self):
        self.runner = ConcurrentTopic02Runner()

    def test_concurrent_requests_keep_contexts_and_terminals_isolated(self):
        cases = (
            ("CONCURRENT-A", "succeeded", 1),
            ("CONCURRENT-B", "cancelled", 2),
            ("CONCURRENT-C", "timed_out", 3),
            ("CONCURRENT-D", "failed", 4),
        )
        requests = [
            synthetic_request(label, deadline=8, duration_ticks=duration)
            for label, _, duration in cases
        ]
        all_operations_started = threading.Barrier(len(cases))

        def invoke(request, outcome):
            def operation():
                all_operations_started.wait(timeout=5)
                return outcome

            return self.runner.execute(request, operation)

        with ThreadPoolExecutor(max_workers=len(cases)) as executor:
            futures = [
                executor.submit(invoke, request, outcome)
                for request, (_, outcome, _) in zip(requests, cases)
            ]
            responses = [future.result(timeout=5) for future in futures]

        snapshot = self.runner.snapshot()
        self.assertEqual(
            {request["idempotency_key"] for request in requests},
            set(snapshot),
        )
        for request, response, (_, outcome, duration) in zip(
            requests, responses, cases
        ):
            with self.subTest(run_id=request["run_id"]):
                self.assertTrue(response["ok"])
                result = response["result"]
                self.assertEqual(request["request_id"], result["batch_id"])
                self.assertEqual("parallel", result["mode"])
                self.assertEqual(1, result["max_in_flight"])
                self.assertEqual(1, len(result["runs"]))
                run = result["runs"][0]
                self.assertEqual(request["run_id"], run["run_id"])
                self.assertEqual(outcome, run["outcome"])
                expected_finish = (
                    request["deadline"] if outcome == "timed_out" else duration
                )
                self.assertEqual(expected_finish, run["finished_at"])
                context = snapshot[request["idempotency_key"]]
                self.assertEqual(request, context["request"])
                self.assertEqual(response, context["response"])
                self.assertEqual(outcome, context["terminal_state"])
                self.assertEqual((outcome,), context["terminal_history"])

        original_run_id = requests[0]["run_id"]
        responses[0]["result"]["runs"][0]["run_id"] = "SYNTH-MUTATED-RESPONSE"
        self.assertEqual(
            original_run_id,
            self.runner.snapshot()[requests[0]["idempotency_key"]]["response"][
                "result"
            ]["runs"][0]["run_id"],
        )

    def test_duplicate_idempotency_key_executes_once_and_replays_response(self):
        request = synthetic_request("DUPLICATE")
        caller_count = 6
        callers_ready = threading.Barrier(caller_count)
        operation_started = threading.Event()
        finish_operation = threading.Event()
        operation_lock = threading.Lock()
        operation_calls = 0

        def operation():
            nonlocal operation_calls
            with operation_lock:
                operation_calls += 1
            operation_started.set()
            if not finish_operation.wait(timeout=5):
                raise TimeoutError("synthetic operation was not released")
            return "succeeded"

        def invoke():
            callers_ready.wait(timeout=5)
            return self.runner.execute(request, operation)

        with ThreadPoolExecutor(max_workers=caller_count) as executor:
            futures = [executor.submit(invoke) for _ in range(caller_count)]
            try:
                self.assertTrue(operation_started.wait(timeout=5))
            finally:
                finish_operation.set()
            responses = [future.result(timeout=5) for future in futures]

        self.assertEqual(1, operation_calls)
        for response in responses:
            self.assertEqual(responses[0], response)
        for response in responses[1:]:
            self.assertIsNot(responses[0], response)

        def unexpected_operation():
            self.fail("an idempotent replay must not execute the operation again")

        replay = self.runner.execute(deepcopy(request), unexpected_operation)
        self.assertEqual(responses[0], replay)
        context = self.runner.snapshot()[request["idempotency_key"]]
        self.assertEqual("succeeded", context["terminal_state"])
        self.assertEqual(("succeeded",), context["terminal_history"])

    def test_conflicting_key_reuse_cannot_replace_original_request(self):
        request = synthetic_request("KEY-CONFLICT")
        original = self.runner.execute(request, lambda: "succeeded")
        conflicting_request = deepcopy(request)
        conflicting_request["run_id"] = "SYNTH-T02-RUN-KEY-CONFLICT-OTHER"

        conflict = self.runner.execute(
            conflicting_request,
            lambda: self.fail("a conflicting request must not execute"),
        )

        self.assertFalse(conflict["ok"])
        self.assertEqual(
            "IDEMPOTENCY_KEY_CONFLICT", conflict["error"]["code"]
        )
        self.assertEqual(
            "input.idempotency_key", conflict["error"]["issues"][0]["path"]
        )
        context = self.runner.snapshot()[request["idempotency_key"]]
        self.assertEqual(request, context["request"])
        self.assertEqual(original, context["response"])
        self.assertEqual(("succeeded",), context["terminal_history"])

    def test_deadline_at_cutoff_wins_and_late_completion_cannot_overwrite(self):
        request = synthetic_request("DEADLINE-FIRST", deadline=5)
        operation_started = threading.Event()
        finish_operation = threading.Event()

        def operation():
            operation_started.set()
            if not finish_operation.wait(timeout=5):
                raise TimeoutError("synthetic completion was not released")
            return "succeeded"

        with ThreadPoolExecutor(max_workers=1) as executor:
            completion = executor.submit(self.runner.execute, request, operation)
            self.assertTrue(operation_started.wait(timeout=5))
            try:
                self.assertIsNone(
                    self.runner.expire(request["idempotency_key"], now=4)
                )
                running = self.runner.snapshot()[request["idempotency_key"]]
                self.assertIsNone(running["terminal_state"])
                self.assertEqual((), running["terminal_history"])

                expired = self.runner.expire(request["idempotency_key"], now=5)
            finally:
                finish_operation.set()
            completed = completion.result(timeout=5)

        self.assertEqual("timed_out", expired["result"]["runs"][0]["outcome"])
        self.assertEqual(5, expired["result"]["runs"][0]["finished_at"])
        self.assertEqual(expired, completed)
        self.assertEqual(
            expired, self.runner.expire(request["idempotency_key"], now=6)
        )
        context = self.runner.snapshot()[request["idempotency_key"]]
        self.assertEqual("timed_out", context["terminal_state"])
        self.assertEqual(("timed_out",), context["terminal_history"])

    def test_committed_completion_survives_later_deadline_expiry(self):
        request = synthetic_request("COMPLETION-FIRST", deadline=5)

        completed = self.runner.execute(request, lambda: "succeeded")
        expired = self.runner.expire(request["idempotency_key"], now=5)

        self.assertEqual("succeeded", completed["result"]["runs"][0]["outcome"])
        self.assertEqual(completed, expired)
        context = self.runner.snapshot()[request["idempotency_key"]]
        self.assertEqual("succeeded", context["terminal_state"])
        self.assertEqual(("succeeded",), context["terminal_history"])

    def test_exceptions_clean_uncommitted_context_and_allow_retry(self):
        def fail_operation():
            raise RuntimeError("synthetic operation failure")

        cases = (
            ("OPERATION-EXCEPTION", fail_operation, RuntimeError),
            ("INVALID-OUTCOME", lambda: "running", ValueError),
        )

        for label, operation, expected_error in cases:
            with self.subTest(label=label):
                runner = ConcurrentTopic02Runner()
                request = synthetic_request(label)

                with self.assertRaises(expected_error):
                    runner.execute(request, operation)

                self.assertEqual({}, runner.snapshot())
                recovered = runner.execute(request, lambda: "succeeded")
                self.assertEqual(
                    "succeeded", recovered["result"]["runs"][0]["outcome"]
                )
                self.assertEqual(
                    ("succeeded",),
                    runner.snapshot()[request["idempotency_key"]][
                        "terminal_history"
                    ],
                )

    def test_late_operation_exception_preserves_expired_terminal(self):
        request = synthetic_request("LATE-EXCEPTION", deadline=5)

        def fail_after_expiry():
            expired = self.runner.expire(request["idempotency_key"], now=5)
            self.assertEqual(
                "timed_out", expired["result"]["runs"][0]["outcome"]
            )
            raise RuntimeError("synthetic late operation failure")

        with self.assertRaises(RuntimeError):
            self.runner.execute(request, fail_after_expiry)

        context = self.runner.snapshot()[request["idempotency_key"]]
        self.assertEqual("timed_out", context["terminal_state"])
        self.assertEqual(("timed_out",), context["terminal_history"])


if __name__ == "__main__":
    unittest.main()
