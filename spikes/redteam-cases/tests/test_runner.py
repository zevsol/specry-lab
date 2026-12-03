import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES
import runner


class RunnerTests(unittest.TestCase):
    def test_runs_all_probes_in_stable_case_id_order(self):
        results = runner.run_cases(list(reversed(CASES)))

        self.assertEqual([result["case_id"] for result in results], list(runner.PROBES))
        self.assertEqual(
            [result["case_id"] for result in results],
            [case["id"] for case in CASES],
        )
        cases_by_id = {case["id"]: case for case in CASES}
        for result in results:
            with self.subTest(case_id=result["case_id"]):
                case = cases_by_id[result["case_id"]]
                self.assertEqual(result["category"], case["category"])
                self.assertEqual(result["status"], "detected")
                self.assertIn(result["confidence"], ("high", "medium"))
                self.assertTrue(result["evidence"])
                self.assertTrue(all(isinstance(item, str) for item in result["evidence"]))
                self.assertTrue(result["reason"])
                self.assertTrue(result["human_review_options"])
                self.assertEqual(result["blind_spots"], case["blind_spots"])

    def test_control_inputs_emit_explicit_no_signal_results(self):
        control_cases = [
            {**case, "input": case["control_input"]}
            for case in CASES
        ]

        results = runner.run_cases(control_cases)

        for result in results:
            with self.subTest(case_id=result["case_id"]):
                self.assertEqual(result["status"], "no_signal")
                self.assertEqual(result["confidence"], "not_applicable")
                self.assertEqual(result["evidence"], [])
                self.assertIn("无信号不代表风险不存在", result["reason"])
                self.assertTrue(result["human_review_options"])

    def test_preserves_insufficient_information_from_probe(self):
        cases = copy.deepcopy(CASES)
        context_case = next(case for case in cases if case["id"] == "context_loss")
        context_case["input"]["handoff"] = None

        results = runner.run_cases(cases)
        result = next(item for item in results if item["case_id"] == "context_loss")

        self.assertEqual(result["category"], "交接上下文丢失")
        self.assertEqual(result["status"], "insufficient_information")
        self.assertEqual(result["confidence"], "insufficient")
        self.assertEqual(result["evidence"], ["input.handoff"])
        self.assertTrue(result["reason"].startswith("信息不足："))
        self.assertTrue(result["human_review_options"])

    def test_repeated_runs_are_deterministic_and_do_not_modify_inputs(self):
        snapshot = copy.deepcopy(CASES)

        first = runner.run_cases()
        second = runner.run_cases()

        self.assertEqual(first, second)
        self.assertEqual(CASES, snapshot)
        self.assertEqual(runner.render_json(first), runner.render_json(second))

    def test_control_and_uncertain_runs_also_do_not_modify_inputs(self):
        control_cases = [
            copy.deepcopy({**case, "input": case["control_input"]})
            for case in CASES
        ]
        control_cases[0]["input"] = {}
        snapshot = copy.deepcopy(control_cases)

        runner.run_cases(control_cases)

        self.assertEqual(control_cases, snapshot)

    def test_json_output_is_stable_and_keeps_human_review_details(self):
        rendered = runner.render_json(runner.run_cases())
        payload = json.loads(rendered)

        self.assertTrue(rendered.endswith("\n"))
        self.assertIn("过度拆解", rendered)
        self.assertEqual(
            [result["case_id"] for result in payload],
            list(runner.PROBES),
        )
        for result in payload:
            self.assertIn("category", result)
            self.assertIn("evidence", result)
            self.assertIn("confidence", result)
            self.assertIn("human_review_options", result)

    def test_main_emits_only_json(self):
        stdout = io.StringIO()

        with contextlib.redirect_stdout(stdout):
            exit_code = runner.main()

        self.assertEqual(exit_code, 0)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(len(payload), len(CASES))
        self.assertEqual(
            [result["case_id"] for result in payload],
            list(runner.PROBES),
        )


if __name__ == "__main__":
    unittest.main()
