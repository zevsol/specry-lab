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

from generate_topic_04_mutations import (
    BASE_FIXTURE,
    OUTPUT_FIXTURE,
    SEED,
    build_corpus,
)

TARGET_POINTERS = {
    "/architecture/0/ideaRefs",
    "/flows/0/architectureRefs",
    "/tasks/0/flowRefs",
}


def _parts(pointer):
    return [
        part.replace("~1", "/").replace("~0", "~")
        for part in pointer.split("/")[1:]
    ]


def _resolve(document, parts):
    value = document
    for part in parts:
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def _json_type(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "number"


class Topic04MutationCorpusTests(unittest.TestCase):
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
        self.assertEqual("spike-08-json-mutation-corpus-v1", first["format"])
        self.assertEqual("topic-04", first["topic"])
        self.assertEqual(SEED, first["seed"])
        self.assertEqual(9, len(first["mutations"]))
        self.assertEqual(
            {"missing_field": 3, "additional_field": 3, "type_changed": 3},
            dict(Counter(case["kind"] for case in first["mutations"])),
        )
        self.assertEqual(9, len({case["id"] for case in first["mutations"]}))

        for kind in ("missing_field", "type_changed"):
            paths = {
                case["path"]
                for case in first["mutations"]
                if case["kind"] == kind
            }
            self.assertEqual(TARGET_POINTERS, paths)

        additional_cases = [
            case
            for case in first["mutations"]
            if case["kind"] == "additional_field"
        ]
        self.assertEqual(3, len({case["path"] for case in additional_cases}))
        self.assertEqual(
            {path.rsplit("/", 1)[0] for path in TARGET_POINTERS},
            {case["path"].rsplit("/", 1)[0] for case in additional_cases},
        )

    def test_each_case_applies_only_its_declared_mutation(self):
        for case in build_corpus()["mutations"]:
            with self.subTest(case=case["id"]):
                parts = _parts(case["path"])
                field = parts[-1]
                document = case["document"]
                parent = _resolve(document, parts[:-1])
                base_parent = _resolve(self.base_document, parts[:-1])
                expected = copy.deepcopy(self.base_document)
                expected_parent = _resolve(expected, parts[:-1])

                if case["kind"] == "missing_field":
                    self.assertIn(field, base_parent)
                    self.assertNotIn(field, parent)
                    del expected_parent[field]
                elif case["kind"] == "additional_field":
                    self.assertNotIn(field, base_parent)
                    self.assertIn(field, parent)
                    expected_parent[field] = copy.deepcopy(parent[field])
                else:
                    self.assertEqual("type_changed", case["kind"])
                    self.assertEqual(case["from_type"], _json_type(base_parent[field]))
                    self.assertEqual(case["to_type"], _json_type(parent[field]))
                    self.assertNotEqual(case["from_type"], case["to_type"])
                    expected_parent[field] = copy.deepcopy(parent[field])

                self.assertEqual(expected, document)

    def test_cli_regenerates_byte_identical_fixture(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "src" / "generate_topic_04_mutations.py"),
        ]
        with tempfile.TemporaryDirectory(dir=OUTPUT_FIXTURE.parent) as temporary_dir:
            output_path = Path(temporary_dir) / "topic-04.json"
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
