import importlib
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
load_document = importlib.import_module(
    "alias_深度与展开上限"
).load_document


class AliasDepthAndExpansionLimitTests(unittest.TestCase):
    def test_valid_fixture_at_both_limits_is_accepted_deterministically(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "alias-深度与展开上限-valid.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        first = load_document(
            fixture["yaml"], fixture["source"], **fixture["limits"]
        )
        second = load_document(
            fixture["yaml"], fixture["source"], **fixture["limits"]
        )

        self.assertIs(first.valid, True)
        self.assertEqual(fixture["expected"]["document"], first.document)
        self.assertEqual(
            "ok", first.document["root"]["inner"]["inner"]["value"]
        )
        self.assertEqual(fixture["expected"]["diagnostics"], first.diagnostics)
        self.assertEqual(first, second)

    def test_depth_above_limit_rejects_outermost_alias_deterministically(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "alias-深度与展开上限-valid.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        source = "<synthetic-depth>"

        first = load_document(
            fixture["yaml"],
            source,
            max_alias_depth=2,
            max_alias_expansions=6,
        )
        second = load_document(
            fixture["yaml"],
            source,
            max_alias_depth=2,
            max_alias_expansions=6,
        )

        self.assertIs(first.valid, False)
        self.assertIsNone(first.document)
        self.assertEqual(1, len(first.diagnostics))

        diagnostic = first.diagnostics[0]
        self.assertEqual("alias-depth-exceeded", diagnostic.code)
        self.assertEqual(source, diagnostic.source)
        self.assertEqual("root", diagnostic.path)
        self.assertEqual(6, diagnostic.line)
        self.assertEqual(7, diagnostic.column)
        self.assertEqual("alias depth 3 exceeds limit 2", diagnostic.message)
        self.assertEqual(
            "<synthetic-depth>:6:7: root: alias-depth-exceeded: "
            "alias depth 3 exceeds limit 2",
            str(diagnostic),
        )
        self.assertEqual(first.diagnostics, second.diagnostics)
        self.assertEqual(
            [str(item) for item in first.diagnostics],
            [str(item) for item in second.diagnostics],
        )

    def test_multiple_depth_diagnostics_have_exact_stable_source_order(self):
        source = "<synthetic-order>"
        yaml_text = (
            "a: &a {value: ok}\n"
            "b: &b\n"
            "  inner: *a\n"
            "c: &c\n"
            "  inner: *b\n"
            "zeta: *c\n"
            "alpha: *c\n"
        )

        first = load_document(
            yaml_text,
            source,
            max_alias_depth=2,
            max_alias_expansions=20,
        )
        second = load_document(
            yaml_text,
            source,
            max_alias_depth=2,
            max_alias_expansions=20,
        )

        self.assertIs(first.valid, False)
        self.assertIsNone(first.document)
        self.assertEqual(
            [
                (
                    "alias-depth-exceeded",
                    "zeta",
                    6,
                    7,
                    "alias depth 3 exceeds limit 2",
                ),
                (
                    "alias-depth-exceeded",
                    "alpha",
                    7,
                    8,
                    "alias depth 3 exceeds limit 2",
                ),
            ],
            [
                (item.code, item.path, item.line, item.column, item.message)
                for item in first.diagnostics
            ],
        )
        self.assertEqual(first.diagnostics, second.diagnostics)
        self.assertEqual(
            [str(item) for item in first.diagnostics],
            [str(item) for item in second.diagnostics],
        )

    def test_next_alias_above_expansion_limit_is_rejected_deterministically(self):
        source = "<synthetic-expansion>"
        yaml_text = (
            "base: &base [a, b]\n"
            "root:\n"
            "  - *base\n"
            "  - *base\n"
            "  - *base\n"
        )

        first = load_document(
            yaml_text,
            source,
            max_alias_depth=1,
            max_alias_expansions=2,
        )
        second = load_document(
            yaml_text,
            source,
            max_alias_depth=1,
            max_alias_expansions=2,
        )

        self.assertIs(first.valid, False)
        self.assertIsNone(first.document)
        self.assertEqual(1, len(first.diagnostics))

        diagnostic = first.diagnostics[0]
        self.assertEqual("alias-expansion-exceeded", diagnostic.code)
        self.assertEqual(source, diagnostic.source)
        self.assertEqual("root[2]", diagnostic.path)
        self.assertEqual(5, diagnostic.line)
        self.assertEqual(5, diagnostic.column)
        self.assertEqual("alias expansion 3 exceeds limit 2", diagnostic.message)
        self.assertEqual(
            "<synthetic-expansion>:5:5: root[2]: "
            "alias-expansion-exceeded: alias expansion 3 exceeds limit 2",
            str(diagnostic),
        )
        self.assertEqual(first.diagnostics, second.diagnostics)
        self.assertEqual(
            [str(item) for item in first.diagnostics],
            [str(item) for item in second.diagnostics],
        )

    def test_null_alias_target_at_both_limits_is_accepted_and_preserved(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "alias-深度与展开上限-boundaries.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        case = fixture["cases"]["null-target-at-limits"]

        first = load_document(case["yaml"], case["source"], **case["limits"])
        second = load_document(case["yaml"], case["source"], **case["limits"])

        self.assertIs(first.valid, True)
        self.assertEqual(case["expected"]["document"], first.document)
        self.assertIsNone(first.document["empty"])
        self.assertIsNone(first.document["root"])
        self.assertEqual(case["expected"]["diagnostics"], first.diagnostics)
        self.assertEqual(first, second)

    def test_unicode_anchor_and_paths_at_both_limits_are_accepted(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "alias-深度与展开上限-boundaries.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        case = fixture["cases"]["unicode-anchor-at-limits"]

        first = load_document(case["yaml"], case["source"], **case["limits"])
        second = load_document(case["yaml"], case["source"], **case["limits"])

        self.assertIs(first.valid, True)
        self.assertEqual(case["expected"]["document"], first.document)
        self.assertEqual("雪", first.document["模板"]["值"])
        self.assertEqual({"值": "雪"}, first.document["引用"])
        self.assertEqual(case["expected"]["diagnostics"], first.diagnostics)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
