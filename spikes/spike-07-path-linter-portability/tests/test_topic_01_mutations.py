import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_mutations import FIXTURE_PATH, SEED, build_corpus, corpus_bytes

FAMILIES = {
    "posix": ("", "/"),
    "windows": ("C:\\repo\\", "\\"),
    "unc": ("\\\\server\\share\\repo\\", "\\"),
}


class Topic01MutationCorpusTests(unittest.TestCase):
    def test_checked_in_fixture_matches_fixed_seed_generation(self):
        self.assertEqual(corpus_bytes(), FIXTURE_PATH.read_bytes())
        self.assertEqual(build_corpus(), build_corpus())

        corpus = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(1, corpus["schema_version"])
        self.assertEqual("posix-dot-segment-归一化", corpus["topic"])
        self.assertEqual(70111, SEED)
        self.assertEqual(SEED, corpus["seed"])
        self.assertEqual(
            "fixtures/posix-dot-segment-归一化-valid.json",
            corpus["source_fixture"],
        )

    def test_all_families_have_six_unique_traceable_variants(self):
        cases = build_corpus()["cases"]
        self.assertEqual(18, len(cases))
        self.assertEqual(set(FAMILIES), {case["family"] for case in cases})
        self.assertEqual(len(cases), len({case["id"] for case in cases}))

        for family, (prefix, separator) in FAMILIES.items():
            family_cases = [case for case in cases if case["family"] == family]
            self.assertEqual(6, len(family_cases))
            self.assertTrue(any("認証" in case["path"] for case in family_cases))
            self.assertTrue(
                any(
                    ".." in case["path"].split(separator)
                    for case in family_cases
                )
            )
            self.assertTrue(
                any(
                    "." in case["path"].split(separator)
                    for case in family_cases
                )
            )
            for case in family_cases:
                with self.subTest(case_id=case["id"]):
                    self.assertTrue(case["id"].startswith(f"{family}-"))
                    self.assertTrue(case["source_case_id"])
                    self.assertTrue(case["path"].startswith(prefix))
                    self.assertTrue(case["base_path"].startswith(prefix))
                    self.assertNotEqual(case["base_path"], case["path"])
                    if family == "posix":
                        self.assertFalse(case["path"].startswith("/"))
                        self.assertNotIn("\\", case["path"])
                    else:
                        self.assertNotIn("/", case["path"])

    def test_mutation_metadata_describes_one_dot_segment_insertion(self):
        for case in build_corpus()["cases"]:
            prefix, separator = FAMILIES[case["family"]]
            base = case["base_path"][len(prefix) :].split(separator)
            mutated = case["path"][len(prefix) :].split(separator)
            inserted_segment = "." if case["operation"] == "insert-current" else ".."

            with self.subTest(case_id=case["id"]):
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
                if case["operation"] == "insert-parent-after-normal":
                    self.assertTrue(
                        any(
                            index > 0 and mutated[index - 1] not in (".", "..")
                            for index in insertion_indexes
                        )
                    )

    def test_independent_cli_generations_are_byte_identical(self):
        with tempfile.TemporaryDirectory(
            dir=SPIKE_DIR / "fixtures" / "mutations"
        ) as temporary_directory:
            temporary_path = Path(temporary_directory)
            first_path = temporary_path / "first.json"
            second_path = temporary_path / "second.json"
            generator = SPIKE_DIR / "src" / "topic_01_mutations.py"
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
