import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 稳定_id_不变量 import StableIdInvariantError, run_stable_id_invariant
from 稳定_id_比较 import compare


EMPTY_BEFORE = (
    "STABLE_ID_EMPTY",
    "snapshots.before.id",
    "unit id must be a non-empty string",
)
EMPTY_AFTER = (
    "STABLE_ID_EMPTY",
    "snapshots.after.id",
    "unit id must be a non-empty string",
)
MISMATCH_SEARCH_LOOKUP = (
    "STABLE_ID_MISMATCH",
    "snapshots.after.id",
    "expected snapshots.after.id to equal snapshots.before.id "
    "('search'), got 'lookup'",
)
MISMATCH_EMPTY_LOOKUP = (
    "STABLE_ID_MISMATCH",
    "snapshots.after.id",
    "expected snapshots.after.id to equal snapshots.before.id "
    "(''), got 'lookup'",
)
LENGTH_65 = (
    "STABLE_ID_LENGTH_OUT_OF_RANGE",
    "id_length",
    "id_length must be between 1 and 64",
)

EXPECTED = {
    "valid": {
        "fail_fast": (),
        "collect_all": (),
    },
    "single-mismatch": {
        "fail_fast": (MISMATCH_SEARCH_LOOKUP,),
        "collect_all": (MISMATCH_SEARCH_LOOKUP,),
    },
    "empty-before-and-mismatch": {
        "fail_fast": (EMPTY_BEFORE,),
        "collect_all": (MISMATCH_EMPTY_LOOKUP, EMPTY_BEFORE),
    },
    "empty-both": {
        "fail_fast": (EMPTY_BEFORE,),
        "collect_all": (EMPTY_AFTER, EMPTY_BEFORE),
    },
    "length-and-id-defects": {
        "fail_fast": (LENGTH_65,),
        "collect_all": (LENGTH_65, MISMATCH_EMPTY_LOOKUP, EMPTY_BEFORE),
    },
}


def diagnostic_tuples(result):
    return tuple(
        (diagnostic["code"], diagnostic["location"], diagnostic["message"])
        for diagnostic in result["diagnostics"]
    )


class StableIdComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (SPIKE_DIR / "fixtures" / "稳定-id-不变量-comparison.json").open(
            encoding="utf-8"
        ) as fixture_file:
            cls.comparison_fixture = json.load(fixture_file)
        with (SPIKE_DIR / "fixtures" / "稳定-id-不变量-valid.json").open(
            encoding="utf-8"
        ) as fixture_file:
            cls.valid_fixture = json.load(fixture_file)

    def test_fixed_cases_have_exact_results_for_both_strategies(self):
        comparison = compare(self.comparison_fixture)

        self.assertEqual(list(EXPECTED), [case["case_id"] for case in comparison["cases"]])
        for source, case in zip(self.comparison_fixture["cases"], comparison["cases"]):
            with self.subTest(case_id=source["case_id"]):
                self.assertEqual(
                    {
                        "id_length": source["id_length"],
                        "before_id": source["before_id"],
                        "after_id": source["after_id"],
                    },
                    case["input"],
                )
                for strategy in ("fail_fast", "collect_all"):
                    expected = EXPECTED[source["case_id"]][strategy]
                    actual = case["strategies"][strategy]
                    self.assertEqual(not expected, actual["accepted"])
                    self.assertEqual(expected, diagnostic_tuples(actual))

    def test_collect_all_matches_existing_stable_id_diagnostic_contract(self):
        comparison = compare(self.comparison_fixture)
        by_id = {case["case_id"]: case for case in comparison["cases"]}

        for source in self.comparison_fixture["cases"]:
            with self.subTest(case_id=source["case_id"]):
                fixture = copy.deepcopy(self.valid_fixture)
                fixture["id_length"] = source["id_length"]
                fixture["snapshots"]["before"]["id"] = source["before_id"]
                fixture["snapshots"]["after"]["id"] = source["after_id"]

                try:
                    run_stable_id_invariant(fixture)
                except StableIdInvariantError as caught:
                    existing = tuple(
                        (diagnostic.code, diagnostic.location, diagnostic.message)
                        for diagnostic in caught.diagnostics
                    )
                else:
                    existing = ()

                actual = by_id[source["case_id"]]["strategies"]["collect_all"]
                self.assertEqual(existing, diagnostic_tuples(actual))

    def test_local_command_replays_identical_json(self):
        command = [sys.executable, str(SPIKE_DIR / "src" / "稳定_id_比较.py")]

        first = subprocess.run(
            command,
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        second = subprocess.run(
            command,
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(0, first.returncode, first.stderr)
        self.assertEqual(0, second.returncode, second.stderr)
        self.assertEqual("", first.stderr)
        self.assertEqual("", second.stderr)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(compare(self.comparison_fixture), json.loads(first.stdout))


if __name__ == "__main__":
    unittest.main()
