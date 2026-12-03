import json
import re
import unittest
from pathlib import Path, PurePosixPath


FIXTURES_PATH = Path(__file__).parents[1] / "fixtures" / "cases.json"
IDENTIFIER_PATTERN = re.compile(r"SK-[0-9]{2}")


class FixtureContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with FIXTURES_PATH.open(encoding="utf-8") as fixture_file:
            cls.manifest = json.load(fixture_file)
        cls.cases = cls.manifest["cases"]

    def cases_for(self, rule_id):
        return [case for case in self.cases if case["rule_id"] == rule_id]

    def test_case_ids_are_unique(self):
        case_ids = [case["id"] for case in self.cases]
        self.assertEqual(len(case_ids), len(set(case_ids)))

    def test_paths_are_unique_relative_posix_paths(self):
        self.assertEqual(self.manifest["path_syntax"], "relative-posix")
        for case in self.cases:
            paths = [entry["path"] for entry in case["entries"]]
            self.assertTrue(paths, case["id"])
            self.assertEqual(len(paths), len(set(paths)), case["id"])
            for path in paths:
                with self.subTest(case=case["id"], path=path):
                    self.assertTrue(path)
                    self.assertFalse(path.startswith("/"))
                    self.assertNotRegex(path, r"^[A-Za-z]:")
                    self.assertNotIn("\\", path)
                    self.assertNotIn("", path.split("/"))
                    self.assertNotIn(".", path.split("/"))
                    self.assertNotIn("..", path.split("/"))

    def test_rule_coverage_and_outcomes(self):
        expected_outcomes = {
            "PL001": {"pass", "reject"},
            "PL002": {"pass", "reject"},
            "PL003": {"pass", "reject"},
            "PL004": {"ambiguous"},
        }
        self.assertEqual(
            {case["rule_id"] for case in self.cases}, set(expected_outcomes)
        )
        for rule_id, outcomes in expected_outcomes.items():
            with self.subTest(rule=rule_id):
                self.assertEqual(
                    {case["expected"] for case in self.cases_for(rule_id)}, outcomes
                )

    def test_identifier_format_expectations_match_pattern(self):
        for case in self.cases_for("PL001"):
            self.assertEqual(len(case["entries"]), 1)
            identifier = case["entries"][0]["identifier"]
            with self.subTest(case=case["id"], identifier=identifier):
                matches = IDENTIFIER_PATTERN.fullmatch(identifier) is not None
                self.assertEqual(matches, case["expected"] == "pass")

    def test_scoped_duplicate_expectations_use_parent_scope(self):
        for case in self.cases_for("PL002"):
            self.assertEqual(case["scope"], "parent")
            scoped_identifiers = [
                (PurePosixPath(entry["path"]).parent.as_posix(), entry["identifier"])
                for entry in case["entries"]
            ]
            has_duplicate = len(scoped_identifiers) != len(set(scoped_identifiers))
            with self.subTest(case=case["id"]):
                self.assertEqual(has_duplicate, case["expected"] == "reject")

    def test_path_length_cases_cover_inclusive_boundary(self):
        for case in self.cases_for("PL003"):
            self.assertEqual(len(case["entries"]), 1)
            path = case["entries"][0]["path"]
            actual_length = len(path)
            with self.subTest(case=case["id"], length=actual_length):
                if case["expected"] == "pass":
                    self.assertEqual(actual_length, case["max_length"])
                else:
                    self.assertEqual(case["expected"], "reject")
                    self.assertEqual(actual_length, case["max_length"] + 1)

    def test_unicode_length_is_not_utf8_byte_length(self):
        case = next(
            case
            for case in self.cases
            if case["id"] == "path-length-counts-unicode-code-points"
        )
        path = case["entries"][0]["path"]
        self.assertEqual(len(path), case["max_length"])
        self.assertGreater(len(path.encode("utf-8")), case["max_length"])

    def test_semantic_cases_are_valid_format_but_ambiguous(self):
        for case in self.cases_for("PL004"):
            self.assertEqual(case["expected"], "ambiguous")
            for entry in case["entries"]:
                semantic_name = PurePosixPath(entry["path"]).name
                with self.subTest(case=case["id"], name=semantic_name):
                    self.assertIn(semantic_name, case["ambiguous_names"])
                    self.assertIsNotNone(
                        IDENTIFIER_PATTERN.fullmatch(entry["identifier"])
                    )


if __name__ == "__main__":
    unittest.main()
