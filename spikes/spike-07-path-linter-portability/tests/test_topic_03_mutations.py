import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_03_mutations import FIXTURE_PATH, SEED, build_corpus, corpus_bytes

FAMILIES = ("posix", "windows", "unc")
SOURCE_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "unc-网络路径识别-valid.json"
SOURCE_CASES = json.loads(SOURCE_FIXTURE_PATH.read_text(encoding="utf-8"))["cases"]
SOURCE_BY_ID = {case["id"]: case for case in SOURCE_CASES}


def expected_parts(case: dict) -> tuple[str, str, list[str], int]:
    source_case = SOURCE_BY_ID[case["source_case_id"]]
    expected = source_case["expected"]
    remainder = expected["remainder"]
    remainder_segments = remainder.split("\\") if remainder else []
    segments = [expected["server"], expected["share"], *remainder_segments]

    if case["family"] == "posix":
        return "/", "/", segments, 0
    if case["family"] == "windows":
        return "C:\\", "\\", segments, 0
    return "\\\\", "\\", segments, 2


class Topic03MutationCorpusTests(unittest.TestCase):
    def test_checked_in_fixture_matches_fixed_seed_generation(self):
        self.assertEqual(corpus_bytes(), FIXTURE_PATH.read_bytes())
        self.assertEqual(build_corpus(), build_corpus())

        corpus = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(1, corpus["schema_version"])
        self.assertEqual("unc-网络路径识别", corpus["topic"])
        self.assertEqual(70313, SEED)
        self.assertEqual(SEED, corpus["seed"])
        self.assertEqual(
            "fixtures/unc-网络路径识别-valid.json",
            corpus["source_fixture"],
        )

    def test_all_families_have_four_unique_traceable_variants(self):
        cases = build_corpus()["cases"]
        self.assertEqual(12, len(cases))
        self.assertEqual(set(FAMILIES), {case["family"] for case in cases})
        self.assertEqual(len(cases), len({case["id"] for case in cases}))
        self.assertEqual(len(cases), len({case["path"] for case in cases}))

        for family in FAMILIES:
            family_cases = [case for case in cases if case["family"] == family]
            self.assertEqual(4, len(family_cases))
            self.assertEqual(
                set(SOURCE_BY_ID),
                {case["source_case_id"] for case in family_cases},
            )
            self.assertTrue(
                any(
                    ".." in case["path"].split(expected_parts(case)[1])
                    for case in family_cases
                )
            )
            self.assertTrue(
                any(
                    "." in case["path"].split(expected_parts(case)[1])
                    for case in family_cases
                )
            )
            self.assertTrue(any("café.txt" in case["path"] for case in family_cases))

            for case in family_cases:
                source_case = SOURCE_BY_ID[case["source_case_id"]]
                with self.subTest(case_id=case["id"]):
                    self.assertEqual(f"{family}-{source_case['id']}", case["id"])
                    self.assertNotEqual(case["base_path"], case["path"])
                    if family == "posix":
                        self.assertTrue(case["base_path"].startswith("/"))
                        self.assertNotIn("\\", case["path"])
                    elif family == "windows":
                        self.assertTrue(case["base_path"].startswith("C:\\"))
                        self.assertNotIn("/", case["path"])
                    else:
                        self.assertEqual(source_case["path"], case["base_path"])
                        self.assertTrue(case["path"].startswith("\\\\"))
                        self.assertNotIn("/", case["path"])

    def test_mutation_metadata_describes_one_dot_segment_insertion(self):
        for case in build_corpus()["cases"]:
            prefix, separator, base, protected_count = expected_parts(case)
            mutated = case["path"][len(prefix) :].split(separator)
            inserted_segment = "." if case["operation"] == "insert-current" else ".."

            with self.subTest(case_id=case["id"]):
                self.assertEqual(prefix + separator.join(base), case["base_path"])
                self.assertIn(
                    case["operation"],
                    ("insert-current", "insert-parent", "insert-parent-after-normal"),
                )
                self.assertEqual(len(base) + 1, len(mutated))
                insertion_indexes = [
                    index
                    for index, segment in enumerate(mutated)
                    if segment == inserted_segment
                    and mutated[:index] + mutated[index + 1 :] == base
                ]
                self.assertTrue(insertion_indexes)
                self.assertTrue(
                    all(index >= protected_count for index in insertion_indexes)
                )
                if case["operation"] == "insert-parent-after-normal":
                    self.assertTrue(
                        any(
                            index > protected_count
                            and mutated[index - 1] not in (".", "..")
                            for index in insertion_indexes
                        )
                    )
                if case["family"] == "unc":
                    self.assertEqual(base[:2], mutated[:2])

    def test_independent_cli_generations_are_byte_identical(self):
        with tempfile.TemporaryDirectory(
            dir=SPIKE_DIR / "fixtures" / "mutations"
        ) as temporary_directory:
            temporary_path = Path(temporary_directory)
            first_path = temporary_path / "first.json"
            second_path = temporary_path / "second.json"
            generator = SPIKE_DIR / "src" / "topic_03_mutations.py"
            for output_path in (first_path, second_path):
                subprocess.run(
                    [sys.executable, str(generator), "--output", str(output_path)],
                    check=True,
                    capture_output=True,
                    text=True,
                )

            self.assertEqual(first_path.read_bytes(), second_path.read_bytes())
            self.assertEqual(FIXTURE_PATH.read_bytes(), second_path.read_bytes())


if __name__ == "__main__":
    unittest.main()
