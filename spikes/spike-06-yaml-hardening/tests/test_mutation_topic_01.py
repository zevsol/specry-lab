import importlib
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
mutation = importlib.import_module("mutation_topic_01")
load_document = importlib.import_module(
    "重复_mapping_key_的拒绝与定位"
).load_document


class Topic01MutationCorpusTests(unittest.TestCase):
    def test_fixed_seed_generation_matches_committed_corpus(self):
        first = mutation.render_corpus(mutation.build_corpus())
        second = mutation.render_corpus(mutation.build_corpus())

        self.assertEqual(first, second)
        self.assertEqual(
            first, mutation.OUTPUT_PATH.read_text(encoding="utf-8")
        )

        corpus = json.loads(first)
        cases = corpus["mutations"]
        self.assertEqual(mutation.SEED, corpus["seed"])
        self.assertEqual(mutation.CORPUS_SIZE, len(cases))
        self.assertEqual(len(cases), len({case["id"] for case in cases}))
        self.assertEqual(
            set(mutation.MUTATION_KINDS),
            {case["mutation"] for case in cases},
        )

    def test_every_mutation_replays_with_stable_expected_diagnostics(self):
        corpus = json.loads(mutation.OUTPUT_PATH.read_text(encoding="utf-8"))

        for case in corpus["mutations"]:
            with self.subTest(case=case["id"]):
                first = load_document(case["yaml"], case["source"])
                second = load_document(case["yaml"], case["source"])

                self.assertEqual(case["expected"]["valid"], first.valid)
                self.assertEqual(first.valid, second.valid)
                self.assertEqual(first.document, second.document)
                self.assertEqual(first.diagnostics, second.diagnostics)
                self.assertEqual(
                    case["expected"]["diagnostics"],
                    [
                        {
                            "code": diagnostic.code,
                            "path": diagnostic.path,
                            "line": diagnostic.line,
                            "column": diagnostic.column,
                        }
                        for diagnostic in first.diagnostics
                    ],
                )
                for diagnostic in first.diagnostics:
                    self.assertEqual(case["source"], diagnostic.source)
                if first.valid:
                    self.assertIsNotNone(first.document)
                else:
                    self.assertIsNone(first.document)


if __name__ == "__main__":
    unittest.main()
