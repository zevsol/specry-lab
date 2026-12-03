import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_boundary_combinations import (
    DEFECTS,
    OUTPUT_PATH,
    build_corpus,
    render_corpus,
)
from topic_01_projection_references import (
    ALIAS_DEPTH_LIMIT,
    DIAGNOSTIC_LIMIT,
    load_and_project,
)


class Topic01BoundaryCombinationTests(unittest.TestCase):
    def test_exhaustive_generation_is_deterministic_and_matches_fixture(self):
        first = render_corpus(build_corpus())
        second = render_corpus(build_corpus())

        self.assertEqual(first, second)
        self.assertEqual(first, OUTPUT_PATH.read_text(encoding="utf-8"))

        corpus = build_corpus()
        cases = corpus["cases"]
        self.assertEqual(16, len(cases))
        self.assertEqual(ALIAS_DEPTH_LIMIT, corpus["alias_depth_limit"])
        self.assertEqual(DIAGNOSTIC_LIMIT, corpus["diagnostic_limit"])

        combinations = [case for case in cases if case["id"] != "diagnostic-overflow"]
        self.assertEqual(15, len(combinations))
        for mask in range(1, 1 << len(DEFECTS)):
            expected = [
                defect
                for index, defect in enumerate(DEFECTS)
                if mask & (1 << index)
            ]
            self.assertIn(expected, [case["defects"] for case in combinations])

    def test_every_variant_has_exact_bounded_stable_rejection(self):
        corpus = build_corpus()
        observed_codes = set()

        for case in corpus["cases"]:
            with self.subTest(case=case["id"]):
                first = load_and_project(case["yaml"], case["source"])
                second = load_and_project(case["yaml"], case["source"])

                self.assertIs(first.valid, False)
                self.assertIsNone(first.projection)
                self.assertGreater(len(first.diagnostics), 0)
                self.assertLessEqual(len(first.diagnostics), DIAGNOSTIC_LIMIT)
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
                observed_codes.update(
                    diagnostic.code for diagnostic in first.diagnostics
                )

        self.assertEqual(
            {
                "duplicate-mapping-key",
                "alias-depth-exceeded",
                "missing-reference",
                "invalid-type",
            },
            observed_codes,
        )

    def test_alias_at_depth_limit_is_accepted_as_a_control(self):
        yaml_text = (
            "aliases:\n"
            "  level_0: &level_0 {value: ok}\n"
            "  level_1: &level_1\n"
            "    next: *level_0\n"
            "  level_2: &level_2\n"
            "    next: *level_1\n"
            "data_nodes:\n"
            "  - id: data.present\n"
            "operations:\n"
            "  - id: op.main\n"
            "    input_ids: [data.present]\n"
            "    output_ids: []\n"
        )

        first = load_and_project(yaml_text, "<topic-01-alias-at-limit>")
        second = load_and_project(yaml_text, "<topic-01-alias-at-limit>")

        self.assertIs(first.valid, True)
        self.assertIsNotNone(first.projection)
        self.assertEqual((), first.diagnostics)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
