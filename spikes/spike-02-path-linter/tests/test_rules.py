import json
import sys
import unittest
from pathlib import Path, PurePosixPath


sys.path.insert(0, str(Path(__file__).parents[1]))

from path_linter import Diagnostic, LintEntry, lint_entries


FIXTURES_PATH = Path(__file__).parents[1] / "fixtures" / "cases.json"


class LintRuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with FIXTURES_PATH.open(encoding="utf-8") as fixture_file:
            cls.cases = json.load(fixture_file)["cases"]

    def case(self, case_id):
        return next(case for case in self.cases if case["id"] == case_id)

    def entries_for(self, case):
        return [
            LintEntry(PurePosixPath(entry["path"]), entry["identifier"])
            for entry in case["entries"]
        ]

    def diagnostics_for(self, case, rule_id):
        diagnostics = lint_entries(
            self.entries_for(case), max_path_length=case.get("max_length")
        )
        return [item for item in diagnostics if item.rule_id == rule_id]

    def test_identifier_format_checks_both_sides_of_full_match_boundary(self):
        cases = [case for case in self.cases if case["rule_id"] == "PL001"]
        self.assertEqual({case["expected"] for case in cases}, {"pass", "reject"})

        for case in cases:
            identifier = case["entries"][0]["identifier"]
            path = case["entries"][0]["path"]
            expected = []
            if case["expected"] == "reject":
                expected = [
                    Diagnostic(
                        "PL001",
                        path,
                        f"identifier {identifier!r} must fully match SK-[0-9]{{2}}",
                    )
                ]
            with self.subTest(case=case["id"]):
                self.assertEqual(self.diagnostics_for(case, "PL001"), expected)

    def test_duplicate_identifier_is_rejected_only_within_parent_scope(self):
        allowed = self.case("scoped-duplicate-allowed-across-parents")
        rejected = self.case("scoped-duplicate-rejected-within-parent")

        self.assertEqual(self.diagnostics_for(allowed, "PL002"), [])
        explanation = (
            "identifier SK-03 is duplicated in parent scope capabilities/en"
        )
        expected = [
            Diagnostic("PL002", "capabilities/en/authentication", explanation),
            Diagnostic("PL002", "capabilities/en/authorization", explanation),
        ]
        self.assertEqual(self.diagnostics_for(rejected, "PL002"), expected)
        self.assertEqual(
            lint_entries(reversed(self.entries_for(rejected))), expected
        )

        unique_within_one_parent = [
            LintEntry(PurePosixPath("capabilities/en/first"), "SK-10"),
            LintEntry(PurePosixPath("capabilities/en/second"), "SK-11"),
        ]
        self.assertEqual(lint_entries(unique_within_one_parent), [])

    def test_path_length_accepts_limit_and_rejects_one_code_point_over(self):
        at_limit = self.case("path-length-at-configured-limit")
        above_limit = self.case("path-length-above-configured-limit")

        self.assertEqual(self.diagnostics_for(at_limit, "PL003"), [])
        self.assertEqual(
            self.diagnostics_for(above_limit, "PL003"),
            [
                Diagnostic(
                    "PL003",
                    "alpha/four",
                    "path length 10 exceeds configured maximum 9 Unicode code points",
                )
            ],
        )

    def test_path_length_limit_is_configurable_and_counts_unicode_code_points(self):
        case = self.case("path-length-counts-unicode-code-points")
        entries = self.entries_for(case)
        path = case["entries"][0]["path"]
        self.assertEqual(len(path), 17)
        self.assertGreater(len(path.encode("utf-8")), 17)

        self.assertEqual(lint_entries(entries, max_path_length=17), [])
        self.assertEqual(
            lint_entries(entries, max_path_length=16),
            [
                Diagnostic(
                    "PL003",
                    path,
                    "path length 17 exceeds configured maximum 16 Unicode code points",
                )
            ],
        )

    def test_ambiguous_names_emit_review_outcome_not_pass_or_reject(self):
        case = self.case("semantic-generic-names-need-review")
        entries = self.entries_for(case)
        ambiguous_names = case["ambiguous_names"]

        diagnostics = lint_entries(entries, ambiguous_names=ambiguous_names)

        expected = [
            Diagnostic(
                "PL004",
                "capabilities/en/misc",
                "semantic name 'misc' requires manual meaning confirmation",
                outcome="ambiguous",
            ),
            Diagnostic(
                "PL004",
                "capabilities/ja/その他",
                "semantic name 'その他' requires manual meaning confirmation",
                outcome="ambiguous",
            ),
        ]
        self.assertEqual(diagnostics, expected)
        self.assertEqual(
            lint_entries(reversed(entries), ambiguous_names=ambiguous_names), expected
        )
        for diagnostic in diagnostics:
            self.assertNotIn(diagnostic.outcome, {"pass", "reject"})

    def test_unmatched_name_does_not_emit_semantic_verdict(self):
        entries = [
            LintEntry(PurePosixPath("capabilities/en/authentication"), "SK-09")
        ]

        self.assertEqual(lint_entries(entries, ambiguous_names=["misc"]), [])


if __name__ == "__main__":
    unittest.main()
