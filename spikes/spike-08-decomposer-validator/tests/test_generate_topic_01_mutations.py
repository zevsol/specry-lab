from collections import Counter
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from generate_topic_01_mutations import (
    BASE_FIXTURE,
    OUTPUT_FIXTURE,
    ROOT_FIELDS,
    SEED,
    build_corpus,
)


class Topic01MutationCorpusTests(unittest.TestCase):
    def setUp(self):
        with BASE_FIXTURE.open(encoding="utf-8") as fixture_file:
            self.base_document = json.load(fixture_file)

    def test_fixture_is_reproducible_and_covers_all_mutation_kinds(self):
        first = build_corpus()
        second = build_corpus()
        with OUTPUT_FIXTURE.open(encoding="utf-8") as fixture_file:
            committed = json.load(fixture_file)

        self.assertEqual(first, second)
        self.assertEqual(committed, first)
        self.assertEqual(SEED, first["seed"])
        self.assertEqual(12, len(first["mutations"]))
        self.assertEqual(
            {"missing_field": 4, "additional_field": 4, "type_changed": 4},
            dict(Counter(case["kind"] for case in first["mutations"])),
        )

        for kind in ("missing_field", "type_changed"):
            paths = {
                case["path"]
                for case in first["mutations"]
                if case["kind"] == kind
            }
            self.assertEqual({f"/{field}" for field in ROOT_FIELDS}, paths)

        additional_paths = [
            case["path"]
            for case in first["mutations"]
            if case["kind"] == "additional_field"
        ]
        self.assertEqual(4, len(set(additional_paths)))

    def test_each_case_applies_only_its_declared_mutation(self):
        for case in build_corpus()["mutations"]:
            with self.subTest(case=case["id"]):
                field = case["path"][1:]
                document = case["document"]
                expected = copy.deepcopy(self.base_document)

                if case["kind"] == "missing_field":
                    self.assertNotIn(field, document)
                    del expected[field]
                elif case["kind"] == "additional_field":
                    self.assertNotIn(field, self.base_document)
                    self.assertIn(field, document)
                    expected[field] = document[field]
                else:
                    self.assertEqual("type_changed", case["kind"])
                    self.assertEqual("array", case["from_type"])
                    self.assertNotIsInstance(document[field], list)
                    expected[field] = document[field]

                self.assertEqual(expected, document)

    def test_cli_regenerates_byte_identical_fixture(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "src" / "generate_topic_01_mutations.py"),
        ]
        with tempfile.TemporaryDirectory(dir=OUTPUT_FIXTURE.parent) as temporary_dir:
            output_path = Path(temporary_dir) / "topic-01.json"
            outputs = []
            for hash_seed in ("1", "2"):
                result = subprocess.run(
                    [*command, "--output", str(output_path)],
                    cwd=SPIKE_DIR.parents[1],
                    env=dict(os.environ, PYTHONHASHSEED=hash_seed),
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                self.assertEqual("", result.stdout)
                self.assertEqual("", result.stderr)
                outputs.append(output_path.read_bytes())

        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(OUTPUT_FIXTURE.read_bytes(), outputs[0])


if __name__ == "__main__":
    unittest.main()
