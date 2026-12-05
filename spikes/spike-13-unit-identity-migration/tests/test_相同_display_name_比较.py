import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 相同_display_name_的区分 import DisplayNameDistinctionError
from 相同_display_name_比较 import compare

FIRST = {
    "unit_id": "first",
    "identifier": "a7937b64b8ca",
    "scope": "inbox",
}
SECOND = {
    "unit_id": "second",
    "identifier": "16367aacb67a",
    "scope": "team/catalog",
}
SECOND_IN_INBOX = {
    "unit_id": "second",
    "identifier": "16367aacb67a",
    "scope": "inbox",
}


def expected(status, selected_id, candidates):
    return {
        "status": status,
        "selected_id": selected_id,
        "candidates": candidates,
    }


EXPECTED = {
    "same-name-scope-selects-second": {
        "unscoped": expected("ambiguous", None, [FIRST, SECOND]),
        "scoped_unique": expected("unique", "second", [SECOND]),
    },
    "same-name-without-scope": {
        "unscoped": expected("ambiguous", None, [FIRST, SECOND]),
        "scoped_unique": expected("ambiguous", None, [FIRST, SECOND]),
    },
    "shared-scope-remains-ambiguous": {
        "unscoped": expected("ambiguous", None, [FIRST, SECOND_IN_INBOX]),
        "scoped_unique": expected("ambiguous", None, [FIRST, SECOND_IN_INBOX]),
    },
    "unknown-scope-has-no-scoped-match": {
        "unscoped": expected("ambiguous", None, [FIRST, SECOND]),
        "scoped_unique": expected("not_found", None, []),
    },
    "unicode-normalized-query-scope-selects-first": {
        "unscoped": expected("ambiguous", None, [FIRST, SECOND]),
        "scoped_unique": expected("unique", "first", [FIRST]),
    },
    "missing-name": {
        "unscoped": expected("not_found", None, []),
        "scoped_unique": expected("not_found", None, []),
    },
}


class DisplayNameComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-comparison.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            cls.fixture = json.load(fixture_file)

    def test_fixed_cases_have_exact_results_and_do_not_mutate_shared_input(self):
        original = copy.deepcopy(self.fixture)

        comparison = compare(self.fixture)

        self.assertEqual(original, self.fixture)
        self.assertEqual(list(EXPECTED), [case["case_id"] for case in comparison["cases"]])
        for source, case in zip(self.fixture["cases"], comparison["cases"]):
            with self.subTest(case_id=source["case_id"]):
                self.assertEqual(
                    {
                        "unit_set": source["unit_set"],
                        "query": source["query"],
                        "scope": source["scope"],
                    },
                    case["input"],
                )
                self.assertEqual(EXPECTED[source["case_id"]], case["strategies"])

    def test_shared_index_validation_has_precise_diagnostic(self):
        fixture = copy.deepcopy(self.fixture)
        fixture["unit_sets"]["different-scopes"][0]["display_name"] = ""

        with self.assertRaises(DisplayNameDistinctionError) as caught:
            compare(fixture)

        self.assertEqual(
            [(
                "DISPLAY_NAME_EMPTY",
                "units[0].display_name",
                "display name must be a non-empty string",
            )],
            [
                (diagnostic.code, diagnostic.location, diagnostic.message)
                for diagnostic in caught.exception.diagnostics
            ],
        )

    def test_local_command_replays_identical_json(self):
        command = [sys.executable, str(SPIKE_DIR / "src" / "相同_display_name_比较.py")]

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
        self.assertEqual(compare(self.fixture), json.loads(first.stdout))


if __name__ == "__main__":
    unittest.main()
