import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
from topic_03_e2e_failures import SyntheticSubprocessRunner


FIXTURE_PATH = SPIKE_DIR / "fixtures" / "topic-03-e2e-failures.json"


class Topic03EndToEndFailureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        cls.cases = {case["case_id"]: case for case in fixture["cases"]}

    def run_case(self, case_id):
        case = self.cases[case_id]
        runner = SyntheticSubprocessRunner(
            case["request"], case["grace_period_seconds"]
        )
        self.addCleanup(runner.close)
        executable = None
        if "executable" in case:
            executable = SPIKE_DIR / case["executable"]
            self.assertFalse(executable.exists())

        dispatched = runner.dispatch(case["mode"], executable=executable)
        before_cancel = None
        if case["wait_before_cancel"]:
            before_cancel = runner.wait_for_exit()
        finished = runner.cancel()

        self.assert_expected(case, finished)
        self.assertEqual(finished, runner.cancel())
        return dispatched, before_cancel, finished

    def assert_expected(self, case, actual):
        expected = case["expected"]
        request = case["request"]
        self.assertEqual(expected["runner_state"], actual["runner_state"])
        self.assertEqual(
            tuple(expected["runner_history"]), actual["runner_history"]
        )
        self.assertEqual(
            tuple(expected["terminal_history"]), actual["terminal_history"]
        )
        self.assertEqual(expected["process_state"], actual["process_state"])
        self.assertEqual(expected["returncode"], actual["returncode"])
        self.assertEqual(expected["cleanup"], actual["cleanup"])
        self.assertEqual(
            expected["diagnostic_codes"],
            [issue["code"] for issue in actual["diagnostics"]],
        )

        response = actual["response"]
        self.assertTrue(response["ok"])
        result = response["result"]
        self.assertEqual(request["request_id"], result["fixture_id"])
        self.assertEqual(1, result["execution_count"])
        self.assertEqual(1, len(result["results"]))
        request_result = result["results"][0]
        self.assertEqual("executed", request_result["disposition"])
        self.assertEqual(
            {
                "request_id": request["request_id"],
                "run_id": request["run_id"],
                "idempotency_key": request["idempotency_key"],
                "attempt": request["attempt"],
                "outcome": expected["runner_state"],
            },
            request_result["response"]["result"],
        )

    def assert_running_dispatch(self, dispatched):
        self.assertEqual("running", dispatched["runner_state"])
        self.assertEqual(("running",), dispatched["runner_history"])
        self.assertEqual((), dispatched["terminal_history"])
        self.assertEqual("running", dispatched["process_state"])
        self.assertIsNone(dispatched["returncode"])
        self.assertEqual("pending", dispatched["cleanup"])
        self.assertIsNone(dispatched["response"])
        self.assertEqual([], dispatched["diagnostics"])

    def test_cooperative_cancel_reaps_child_and_commits_cancelled(self):
        dispatched, _, finished = self.run_case("cooperative-cancel")

        self.assert_running_dispatch(dispatched)
        self.assertEqual(0, finished["returncode"])
        self.assertEqual("terminated", finished["cleanup"])

    def test_ignored_termination_is_killed_before_cancelled_commit(self):
        dispatched, _, finished = self.run_case("ignored-term-requires-kill")

        self.assert_running_dispatch(dispatched)
        self.assertEqual("signaled", finished["process_state"])
        self.assertEqual("killed", finished["cleanup"])

    def test_nonzero_exit_before_cancel_commits_failed_and_ignores_late_cancel(self):
        _, before_cancel, finished = self.run_case("nonzero-exit-before-cancel")

        self.assertEqual(finished, before_cancel)
        self.assertEqual(23, finished["returncode"])
        self.assertEqual(
            "SYNTH_CHILD_EXIT_NONZERO",
            finished["diagnostics"][0]["code"],
        )

    def test_dispatch_failure_has_no_child_and_late_cancel_is_idempotent(self):
        dispatched, _, finished = self.run_case("dispatch-executable-missing")

        self.assertEqual(finished, dispatched)
        self.assertEqual("not_started", finished["process_state"])
        self.assertIsNone(finished["returncode"])
        self.assertEqual("dispatch_failed", finished["cleanup"])


if __name__ == "__main__":
    unittest.main()
