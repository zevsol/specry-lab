import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_04_mutations import FIXTURE_PATH, SEED, build_corpus, corpus_bytes
from 混合斜杠规范化 import normalize_mixed_separators

FAMILIES = {
    "posix": ("/", "/"),
    "windows": ("C:\\repo\\", "\\"),
    "unc": ("\\\\server\\share\\repo\\", "\\"),
}
SOURCE_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "混合斜杠规范化-valid.json"
SOURCE_CASES = json.loads(SOURCE_FIXTURE_PATH.read_text(encoding="utf-8"))["cases"]
SOURCE_BY_ID = {case["id"]: case for case in SOURCE_CASES}


def expected_base_path(case: dict) -> str:
    source_case = SOURCE_BY_ID[case["source_case_id"]]
    normalized = source_case["expected_normalized"]
    if normalized.startswith("//"):
        remainder = "/".join(normalized[2:].split("/")[2:])
    elif normalized[1:3] == ":/":
        remainder = normalized[3:]
    else:
        remainder = normalized
    tail = f"{source_case['id']}/{remainder}"
    prefix, separator = FAMILIES[case["family"]]
    return prefix + tail.replace("/", separator)


class Topic04MutationCorpusTests(unittest.TestCase):
    def test_checked_in_fixture_matches_fixed_seed_generation(self):
        self.assertEqual(corpus_bytes(), FIXTURE_PATH.read_bytes())
        self.assertEqual(build_corpus(), build_corpus())

        corpus = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(1, corpus["schema_version"])
        self.assertEqual("混合斜杠规范化", corpus["topic"])
        self.assertEqual(70411, SEED)
        self.assertEqual(SEED, corpus["seed"])
        self.assertEqual(
            "fixtures/混合斜杠规范化-valid.json",
            corpus["source_fixture"],
        )

    def test_all_families_have_six_unique_traceable_variants(self):
        cases = build_corpus()["cases"]
        self.assertEqual(18, len(cases))
        self.assertEqual(set(FAMILIES), {case["family"] for case in cases})
        self.assertEqual(len(cases), len({case["id"] for case in cases}))
        self.assertEqual(len(cases), len({case["path"] for case in cases}))

        for family, (prefix, separator) in FAMILIES.items():
            family_cases = [case for case in cases if case["family"] == family]
            self.assertEqual(6, len(family_cases))
            self.assertEqual(
                set(SOURCE_BY_ID),
                {case["source_case_id"] for case in family_cases},
            )
            self.assertTrue(any("café.md" in case["path"] for case in family_cases))

            for case in family_cases:
                with self.subTest(case_id=case["id"]):
                    self.assertEqual(
                        f"{family}-{case['source_case_id']}",
                        case["id"],
                    )
                    self.assertEqual(expected_base_path(case), case["base_path"])
                    self.assertTrue(case["base_path"].startswith(prefix))
                    self.assertTrue(case["path"].startswith(prefix))
                    self.assertNotEqual(case["base_path"], case["path"])
                    self.assertIn("/", case["path"])
                    self.assertIn("\\", case["path"])
                    self.assertNotIn(
                        "\\" if separator == "/" else "/",
                        case["base_path"],
                    )

    def test_each_mutation_flips_one_separator_and_preserves_normalization(self):
        for case in build_corpus()["cases"]:
            prefix, separator = FAMILIES[case["family"]]
            base_path = case["base_path"]
            path = case["path"]
            offset = case["mutation_offset"]
            replacement = "\\" if separator == "/" else "/"
            operation = (
                "forward-to-backslash"
                if separator == "/"
                else "backslash-to-forward"
            )
            eligible_offsets = [
                index
                for index in range(len(prefix), len(base_path))
                if base_path[index] == separator
            ]

            with self.subTest(case_id=case["id"]):
                self.assertEqual(operation, case["operation"])
                self.assertIn(offset, eligible_offsets)
                self.assertEqual(len(base_path), len(path))
                self.assertEqual(
                    base_path[:offset] + replacement + base_path[offset + 1 :],
                    path,
                )
                self.assertEqual(
                    normalize_mixed_separators(base_path),
                    case["expected_normalized"],
                )
                self.assertEqual(
                    normalize_mixed_separators(path),
                    case["expected_normalized"],
                )
                self.assertEqual(
                    case["expected_normalized"],
                    normalize_mixed_separators(case["expected_normalized"]),
                )
                self.assertEqual(len(path), len(case["expected_normalized"]))

                if case["source_case_id"] == "unicode-and-repeated-separator-preserved":
                    self.assertIn("共享", path)
                    self.assertIn("café.md", path)
                    self.assertIn("//café.md", case["expected_normalized"])

    def test_independent_cli_generations_are_byte_identical(self):
        with tempfile.TemporaryDirectory(
            dir=SPIKE_DIR / "fixtures" / "mutations"
        ) as temporary_directory:
            temporary_path = Path(temporary_directory)
            first_path = temporary_path / "first.json"
            second_path = temporary_path / "second.json"
            generator = SPIKE_DIR / "src" / "topic_04_mutations.py"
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
