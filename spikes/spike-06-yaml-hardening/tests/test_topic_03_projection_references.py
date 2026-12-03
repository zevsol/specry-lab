import importlib
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

load_document = importlib.import_module("多文档分隔符语义").load_document
from topic_01_projection_references import project_document, validate_document


def compose_projection(yaml_text, source):
    loaded = load_document(yaml_text, source)
    if not loaded.valid:
        return loaded, None, None

    diagnostics = validate_document(loaded.document, source)
    projection = None if diagnostics else project_document(loaded.document)
    return loaded, diagnostics, projection


def diagnostic_values(diagnostic):
    return (
        diagnostic.code,
        diagnostic.path,
        diagnostic.message,
        diagnostic.source,
        diagnostic.line,
        diagnostic.column,
    )


class Topic03ProjectionReferenceRegressionTests(unittest.TestCase):
    def test_single_document_with_scalar_markers_feeds_exact_projection(self):
        source = "<topic-03-single-document-projection>"
        yaml_text = (
            "---\n"
            "metadata:\n"
            "  template: |\n"
            "    ---\n"
            "    ...\n"
            "data_nodes:\n"
            "  - id: data.report\n"
            "  - id: data.raw\n"
            "operations:\n"
            "  - id: op.publish\n"
            "    input_ids: [data.report]\n"
            "    output_ids: []\n"
            "  - id: op.collect\n"
            "    input_ids: [data.raw]\n"
            "    output_ids: [data.report]\n"
        )

        first = compose_projection(yaml_text, source)
        second = compose_projection(yaml_text, source)
        loaded, validation_diagnostics, projection = first

        self.assertIs(loaded.valid, True)
        self.assertEqual([], loaded.diagnostics)
        self.assertEqual(
            {
                "metadata": {"template": "---\n...\n"},
                "data_nodes": [
                    {"id": "data.report"},
                    {"id": "data.raw"},
                ],
                "operations": [
                    {
                        "id": "op.publish",
                        "input_ids": ["data.report"],
                        "output_ids": [],
                    },
                    {
                        "id": "op.collect",
                        "input_ids": ["data.raw"],
                        "output_ids": ["data.report"],
                    },
                ],
            },
            loaded.document,
        )
        self.assertEqual([], validation_diagnostics)
        self.assertEqual(
            {
                "data_flow": {
                    "nodes": [
                        {"id": "data.raw", "kind": "data"},
                        {"id": "data.report", "kind": "data"},
                        {"id": "op.collect", "kind": "operation"},
                        {"id": "op.publish", "kind": "operation"},
                    ],
                    "edges": [
                        {
                            "source": "data.raw",
                            "target": "op.collect",
                            "kind": "input",
                        },
                        {
                            "source": "data.report",
                            "target": "op.publish",
                            "kind": "input",
                        },
                        {
                            "source": "op.collect",
                            "target": "data.report",
                            "kind": "output",
                        },
                    ],
                }
            },
            projection,
        )
        self.assertEqual(first, second)

    def test_additional_documents_stop_projection_in_source_diagnostic_order(self):
        source = "<topic-03-multiple-document-projection>"
        yaml_text = (
            "data_nodes:\n"
            "  - id: data.present\n"
            "operations:\n"
            "  - id: op.main\n"
            "    input_ids: [data.present]\n"
            "    output_ids: []\n"
            "---\n"
            "zeta: second\n"
            "---\n"
            "alpha: third\n"
        )

        first = compose_projection(yaml_text, source)
        second = compose_projection(yaml_text, source)
        loaded, validation_diagnostics, projection = first

        self.assertIs(loaded.valid, False)
        self.assertIsNone(loaded.document)
        self.assertIsNone(validation_diagnostics)
        self.assertIsNone(projection)
        self.assertEqual(
            [
                (
                    "multiple-documents",
                    "documents[1]",
                    "additional document is not allowed; "
                    "expected a single document",
                    source,
                    7,
                    1,
                ),
                (
                    "multiple-documents",
                    "documents[2]",
                    "additional document is not allowed; "
                    "expected a single document",
                    source,
                    9,
                    1,
                ),
            ],
            [diagnostic_values(item) for item in loaded.diagnostics],
        )
        self.assertEqual(first, second)

    def test_scalar_markers_preserve_missing_reference_input_order(self):
        source = "<topic-03-scalar-markers-missing-references>"
        yaml_text = (
            "---\n"
            "metadata:\n"
            "  template: |\n"
            "    ---\n"
            "    ...\n"
            "data_nodes:\n"
            "  - id: data.known\n"
            "operations:\n"
            "  - id: op.z\n"
            "    input_ids: [data.known, data.missing-z, data.missing-a]\n"
            "    output_ids: [data.missing-output]\n"
        )

        first = compose_projection(yaml_text, source)
        second = compose_projection(yaml_text, source)
        loaded, validation_diagnostics, projection = first

        self.assertIs(loaded.valid, True)
        self.assertEqual([], loaded.diagnostics)
        self.assertEqual("---\n...\n", loaded.document["metadata"]["template"])
        self.assertIsNone(projection)
        self.assertEqual(
            [
                (
                    "missing-reference",
                    "operations[0].input_ids[1]",
                    "missing data node ID 'data.missing-z' referenced by 'op.z'",
                    source,
                    None,
                    None,
                ),
                (
                    "missing-reference",
                    "operations[0].input_ids[2]",
                    "missing data node ID 'data.missing-a' referenced by 'op.z'",
                    source,
                    None,
                    None,
                ),
                (
                    "missing-reference",
                    "operations[0].output_ids[0]",
                    "missing data node ID 'data.missing-output' referenced by 'op.z'",
                    source,
                    None,
                    None,
                ),
            ],
            [diagnostic_values(item) for item in validation_diagnostics],
        )
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
