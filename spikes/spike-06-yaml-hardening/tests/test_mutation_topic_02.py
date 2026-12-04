import collections
import importlib
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
mutation = importlib.import_module("mutation_topic_02")
load_document = importlib.import_module(
    "alias_深度与展开上限"
).load_document


class Topic02MutationCorpusTests(unittest.TestCase):
    def test_fixed_seed_generation_matches_committed_corpus(self):
        first = mutation.render_corpus(mutation.build_corpus())
        second = mutation.render_corpus(mutation.build_corpus())

        self.assertEqual(first, second)
        self.assertEqual(
            first, mutation.OUTPUT_PATH.read_text(encoding="utf-8")
        )

        corpus = json.loads(first)
        cases = corpus["mutations"]
        self.assertEqual(60211, mutation.SEED)
        self.assertEqual(mutation.SEED, corpus["seed"])
        self.assertEqual(mutation.CORPUS_SIZE, len(cases))
        self.assertEqual(len(cases), len({case["id"] for case in cases}))
        self.assertEqual(
            {kind: mutation.REPETITIONS for kind in mutation.MUTATION_KINDS},
            dict(collections.Counter(case["mutation"] for case in cases)),
        )

    def test_every_mutation_replays_with_stable_expected_result(self):
        corpus = json.loads(mutation.OUTPUT_PATH.read_text(encoding="utf-8"))

        for case in corpus["mutations"]:
            with self.subTest(case=case["id"]):
                first = load_document(
                    case["yaml"], case["source"], **case["limits"]
                )
                second = load_document(
                    case["yaml"], case["source"], **case["limits"]
                )

                self.assertEqual(case["expected"]["valid"], first.valid)
                self.assertEqual(case["expected"]["document"], first.document)
                self.assertEqual(
                    case["expected"]["diagnostics"],
                    [
                        {
                            "code": diagnostic.code,
                            "path": diagnostic.path,
                            "message": diagnostic.message,
                            "source": diagnostic.source,
                            "line": diagnostic.line,
                            "column": diagnostic.column,
                        }
                        for diagnostic in first.diagnostics
                    ],
                )
                self.assertEqual(first, second)
                self.assertEqual(
                    [str(item) for item in first.diagnostics],
                    [str(item) for item in second.diagnostics],
                )


if __name__ == "__main__":
    unittest.main()
