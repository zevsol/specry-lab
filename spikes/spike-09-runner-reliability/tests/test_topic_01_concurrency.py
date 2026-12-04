from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import sys
import threading
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
from topic_01_concurrency import ConcurrentTopic01Runner


def synthetic_request(label, deadline=10):
    return {
        "request_id": f"SYNTH-T01-REQUEST-{label}",
        "run_id": f"SYNTH-T01-RUN-{label}",
        "idempotency_key": f"synth-t01-idempotency-{label}",
        "deadline": deadline,
    }


class Topic01ConcurrencyTests(unittest.TestCase):
    def setUp(self):
        self.runner = ConcurrentTopic01Runner()

    def test_concurrent_requests_keep_contexts_and_terminals_isolated(self):
        cases = (
            ("CONCURRENT-A", "succeed", "succeeded"),
            ("CONCURRENT-B", "cancel", "cancelled"),
            ("CONCURRENT-C", "timeout", "timed_out"),
            ("CONCURRENT-D", "fail", "failed"),
        )
        requests = [synthetic_request(label) for label, _, _ in cases]
        all_operations_started = threading.Barrier(len(cases))

        def invoke(request, event):
            def operation():
                all_operations_started.wait(timeout=5)
                return event

            return self.runner.execute(request, operation)

        with ThreadPoolExecutor(max_workers=len(cases)) as executor:
            futures = [
                executor.submit(invoke, request, event)
                for request, (_, event, _) in zip(requests, cases)
            ]
            responses = [future.result(timeout=5) for future in futures]

        snapshot = self.runner.snapshot()
        self.assertEqual(
            {request["idempotency_key"] for request in requests},
            set(snapshot),
        )
        for request, response, (_, event, terminal_state) in zip(
            requests, responses, cases
        ):
            with self.subTest(run_id=request["run_id"]):
                self.assertTrue(response["ok"])
                self.assertEqual(request["run_id"], response["result"]["run_id"])
                self.assertEqual(event, response["result"]["event"])
                self.assertEqual(terminal_state, response["result"]["to_state"])
                context = snapshot[request["idempotency_key"]]
                self.assertEqual(request, context["request"])
                self.assertEqual(response, context["response"])
                self.assertEqual(terminal_state, context["terminal_state"])
                self.assertEqual((terminal_state,), context["terminal_history"])

        original_run_id = requests[0]["run_id"]
        responses[0]["result"]["run_id"] = "SYNTH-MUTATED-RESPONSE"
        self.assertEqual(
            original_run_id,
            self.runner.snapshot()[requests[0]["idempotency_key"]]["response"][
                "result"
            ]["run_id"],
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
            return "succeed"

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
        for response in responses[1:]:
            self.assertEqual(responses[0], response)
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
        original = self.runner.execute(request, lambda: "succeed")
        conflicting_request = deepcopy(request)
        conflicting_request["run_id"] = "SYNTH-T01-RUN-KEY-CONFLICT-OTHER"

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
            return "succeed"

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

        self.assertEqual("timed_out", expired["result"]["to_state"])
        self.assertEqual(expired, completed)
        self.assertEqual(
            expired, self.runner.expire(request["idempotency_key"], now=6)
        )
        context = self.runner.snapshot()[request["idempotency_key"]]
        self.assertEqual("timed_out", context["terminal_state"])
        self.assertEqual(("timed_out",), context["terminal_history"])

    def test_committed_completion_survives_later_deadline_expiry(self):
        request = synthetic_request("COMPLETION-FIRST", deadline=5)

        completed = self.runner.execute(request, lambda: "succeed")
        expired = self.runner.expire(request["idempotency_key"], now=5)

        self.assertEqual("succeeded", completed["result"]["to_state"])
        self.assertEqual(completed, expired)
        context = self.runner.snapshot()[request["idempotency_key"]]
        self.assertEqual("succeeded", context["terminal_state"])
        self.assertEqual(("succeeded",), context["terminal_history"])

    def test_exceptions_clean_uncommitted_context_and_allow_retry(self):
        def fail_operation():
            raise RuntimeError("synthetic operation failure")

        cases = (
            ("OPERATION-EXCEPTION", fail_operation, RuntimeError),
            ("COMMIT-EXCEPTION", lambda: "not-a-terminal-event", ValueError),
        )

        for label, operation, expected_error in cases:
            with self.subTest(label=label):
                runner = ConcurrentTopic01Runner()
                request = synthetic_request(label)

                with self.assertRaises(expected_error):
                    runner.execute(request, operation)

                self.assertEqual({}, runner.snapshot())
                recovered = runner.execute(request, lambda: "succeed")
                self.assertEqual("succeeded", recovered["result"]["to_state"])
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
            self.assertEqual("timed_out", expired["result"]["to_state"])
            raise RuntimeError("synthetic late operation failure")

        with self.assertRaises(RuntimeError):
            self.runner.execute(request, fail_after_expiry)

        context = self.runner.snapshot()[request["idempotency_key"]]
        self.assertEqual("timed_out", context["terminal_state"])
        self.assertEqual(("timed_out",), context["terminal_history"])


if __name__ == "__main__":
    unittest.main()
