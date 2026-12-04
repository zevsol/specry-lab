import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_05_mutations import FIXTURE_PATH, SEED, build_corpus, corpus_bytes
from url_percent_escape_解码策略 import decode_url_percent_escapes

FAMILIES = {
    "posix": ("/", "/"),
    "windows": ("C:\\repo\\", "\\"),
    "unc": ("\\\\server\\share\\repo\\", "\\"),
}
SOURCE_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "url-percent-escape-解码策略-valid.json"
SOURCE_CASES = json.loads(SOURCE_FIXTURE_PATH.read_text(encoding="utf-8"))["cases"]
SOURCE_BY_ID = {case["id"]: case for case in SOURCE_CASES}


def expected_parts(case: dict) -> tuple[str, str, str, str]:
    source_case = SOURCE_BY_ID[case["source_case_id"]]
    prefix, separator = FAMILIES[case["family"]]
    protected_prefix = prefix + source_case["id"] + separator
    base_path = protected_prefix + source_case["path"].replace("/", separator)
    expected_decoded = protected_prefix + source_case["expected_decoded"].replace(
        "/", separator
    )
    return protected_prefix, separator, base_path, expected_decoded


def eligible_offsets(base_path: str, protected_prefix: str) -> list[int]:
    offsets = []
    index = len(protected_prefix)
    while index < len(base_path):
        character = base_path[index]
        if character == "%":
            index += 3
            continue
        if character.isascii() and character.isalpha():
            offsets.append(index)
        index += 1
    return offsets


class Topic05MutationCorpusTests(unittest.TestCase):
    def test_checked_in_fixture_matches_fixed_seed_generation(self):
        self.assertEqual(corpus_bytes(), FIXTURE_PATH.read_bytes())
        self.assertEqual(build_corpus(), build_corpus())

        corpus = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(1, corpus["schema_version"])
        self.assertEqual("url-percent-escape-解码策略", corpus["topic"])
        self.assertEqual(70511, SEED)
        self.assertEqual(SEED, corpus["seed"])
        self.assertEqual(
            "fixtures/url-percent-escape-解码策略-valid.json",
            corpus["source_fixture"],
        )

    def test_all_families_have_five_unique_traceable_variants(self):
        cases = build_corpus()["cases"]
        self.assertEqual(15, len(cases))
        self.assertEqual(set(FAMILIES), {case["family"] for case in cases})
        self.assertEqual(len(cases), len({case["id"] for case in cases}))
        self.assertEqual(len(cases), len({case["path"] for case in cases}))

        for family in FAMILIES:
            family_cases = [case for case in cases if case["family"] == family]
            self.assertEqual(5, len(family_cases))
            self.assertEqual(
                set(SOURCE_BY_ID),
                {case["source_case_id"] for case in family_cases},
            )
            self.assertTrue(any("共享" in case["path"] for case in family_cases))
            self.assertTrue(any("é" in case["path"] for case in family_cases))

            for case in family_cases:
                protected_prefix, _, base_path, _ = expected_parts(case)
                with self.subTest(case_id=case["id"]):
                    self.assertEqual(
                        f"{family}-{case['source_case_id']}",
                        case["id"],
                    )
                    self.assertEqual(base_path, case["base_path"])
                    self.assertTrue(case["base_path"].startswith(protected_prefix))
                    self.assertTrue(case["path"].startswith(protected_prefix))
                    self.assertNotEqual(case["base_path"], case["path"])
                    if family == "posix":
                        self.assertNotIn("\\", case["path"])
                    else:
                        self.assertNotIn("/", case["path"])

    def test_each_mutation_encodes_one_literal_and_preserves_decoding(self):
        preserved_escapes = {
            "utf8-multibyte": ("%C3%A9",),
            "ascii-space-and-literal-plus": ("%20",),
            "plain-unicode-unchanged": (),
            "encoded-dot-segment-decoded-only": ("%2E%2E",),
            "double-encoded-separator-one-pass": ("%252F",),
        }

        for case in build_corpus()["cases"]:
            protected_prefix, _, base_path, expected_decoded = expected_parts(case)
            path = case["path"]
            offset = case["mutation_offset"]
            offsets = eligible_offsets(base_path, protected_prefix)

            with self.subTest(case_id=case["id"]):
                self.assertEqual("percent-encode-ascii-letter", case["operation"])
                self.assertIn(offset, offsets)
                self.assertEqual(expected_decoded, case["expected_decoded"])
                self.assertEqual(len(base_path) + 2, len(path))
                replacement = f"%{ord(base_path[offset]):02X}"
                self.assertEqual(
                    base_path[:offset] + replacement + base_path[offset + 1 :],
                    path,
                )
                self.assertEqual(expected_decoded, decode_url_percent_escapes(base_path))
                self.assertEqual(expected_decoded, decode_url_percent_escapes(path))
                for escape in preserved_escapes[case["source_case_id"]]:
                    self.assertIn(escape, path)
                if case["source_case_id"] == "ascii-space-and-literal-plus":
                    self.assertIn("+", path)

    def test_independent_cli_generations_are_byte_identical(self):
        with tempfile.TemporaryDirectory(
            dir=SPIKE_DIR / "fixtures" / "mutations"
        ) as temporary_directory:
            temporary_path = Path(temporary_directory)
            first_path = temporary_path / "first.json"
            second_path = temporary_path / "second.json"
            generator = SPIKE_DIR / "src" / "topic_05_mutations.py"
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
