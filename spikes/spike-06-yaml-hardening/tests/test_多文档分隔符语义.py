import importlib
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
load_document = importlib.import_module("多文档分隔符语义").load_document


class MultiDocumentSeparatorSemanticsTests(unittest.TestCase):
    def test_valid_fixture_preserves_block_scalar_separator_text(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "多文档分隔符语义-valid.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        first = load_document(fixture["yaml"], fixture["source"])
        second = load_document(fixture["yaml"], fixture["source"])

        self.assertEqual(fixture["expected"]["valid"], first.valid)
        self.assertEqual(fixture["expected"]["document"], first.document)
        self.assertIsInstance(first.document, dict)
        self.assertEqual("specry", first.document["metadata"]["owner"])
        self.assertEqual(
            "---\n...\n", first.document["metadata"]["template"]
        )
        self.assertEqual(fixture["expected"]["diagnostics"], first.diagnostics)
        self.assertEqual(first, second)

    def test_second_nonempty_document_is_rejected_at_its_separator(self):
        source = "<synthetic-multiple>"
        yaml_text = (
            "metadata:\n"
            "  owner: first\n"
            "---\n"
            "metadata:\n"
            "  owner: second\n"
        )

        first = load_document(yaml_text, source)
        second = load_document(yaml_text, source)

        self.assertIs(first.valid, False)
        self.assertIsNone(first.document)
        self.assertEqual(1, len(first.diagnostics))

        diagnostic = first.diagnostics[0]
        self.assertEqual("multiple-documents", diagnostic.code)
        self.assertEqual(source, diagnostic.source)
        self.assertEqual("documents[1]", diagnostic.path)
        self.assertEqual((3, 1), (diagnostic.line, diagnostic.column))
        self.assertEqual(
            "additional document is not allowed; expected a single document",
            diagnostic.message,
        )
        self.assertEqual(
            "<synthetic-multiple>:3:1: documents[1]: multiple-documents: "
            "additional document is not allowed; expected a single document",
            str(diagnostic),
        )
        self.assertEqual(first.diagnostics, second.diagnostics)
        self.assertEqual(
            [str(item) for item in first.diagnostics],
            [str(item) for item in second.diagnostics],
        )
        self.assertEqual(first, second)

    def test_multiple_additional_documents_have_exact_stable_source_order(self):
        source = "<synthetic-multiple-order>"
        yaml_text = (
            "zeta: first\n"
            "---\n"
            "zeta: second\n"
            "---\n"
            "alpha: third\n"
        )

        first = load_document(yaml_text, source)
        second = load_document(yaml_text, source)

        self.assertIs(first.valid, False)
        self.assertIsNone(first.document)
        self.assertEqual(
            [
                (
                    "multiple-documents",
                    source,
                    "documents[1]",
                    2,
                    1,
                    "additional document is not allowed; "
                    "expected a single document",
                ),
                (
                    "multiple-documents",
                    source,
                    "documents[2]",
                    4,
                    1,
                    "additional document is not allowed; "
                    "expected a single document",
                ),
            ],
            [
                (
                    item.code,
                    item.source,
                    item.path,
                    item.line,
                    item.column,
                    item.message,
                )
                for item in first.diagnostics
            ],
        )
        self.assertEqual(
            [
                "<synthetic-multiple-order>:2:1: documents[1]: "
                "multiple-documents: additional document is not allowed; "
                "expected a single document",
                "<synthetic-multiple-order>:4:1: documents[2]: "
                "multiple-documents: additional document is not allowed; "
                "expected a single document",
            ],
            [str(item) for item in first.diagnostics],
        )
        self.assertEqual(first.diagnostics, second.diagnostics)
        self.assertEqual(
            [str(item) for item in first.diagnostics],
            [str(item) for item in second.diagnostics],
        )
        self.assertEqual(first, second)

    def test_empty_stream_boundary_is_accepted_as_null_document(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "多文档分隔符语义-boundaries.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        case = fixture["cases"]["empty-stream"]

        first = load_document(case["yaml"], case["source"])
        second = load_document(case["yaml"], case["source"])

        self.assertEqual("", case["yaml"])
        self.assertIs(first.valid, True)
        self.assertIsNone(first.document)
        self.assertEqual(case["expected"]["valid"], first.valid)
        self.assertEqual(case["expected"]["document"], first.document)
        self.assertEqual(case["expected"]["diagnostics"], first.diagnostics)
        self.assertEqual(first, second)

    def test_unicode_second_document_is_rejected_at_actual_separator(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "多文档分隔符语义-boundaries.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        case = fixture["cases"]["unicode-second-document"]

        first = load_document(case["yaml"], case["source"])
        second = load_document(case["yaml"], case["source"])

        self.assertIn("雪", case["yaml"])
        self.assertIn("雨", case["yaml"])
        self.assertIs(first.valid, False)
        self.assertIsNone(first.document)
        self.assertEqual(1, len(first.diagnostics))

        diagnostic = first.diagnostics[0]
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
            ],
        )
        self.assertEqual("multiple-documents", diagnostic.code)
        self.assertEqual("<合成-多文档>", diagnostic.source)
        self.assertEqual((3, 1), (diagnostic.line, diagnostic.column))
        self.assertEqual(
            "<合成-多文档>:3:1: documents[1]: multiple-documents: "
            "additional document is not allowed; expected a single document",
            str(diagnostic),
        )
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
