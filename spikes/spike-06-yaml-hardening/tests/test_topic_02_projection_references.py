import importlib
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

load_alias_document = importlib.import_module(
    "alias_深度与展开上限"
).load_document
from topic_01_projection_references import project_document, validate_document


def compose_projection(
    yaml_text, source, *, max_alias_depth, max_alias_expansions
):
    loaded = load_alias_document(
        yaml_text,
        source,
        max_alias_depth=max_alias_depth,
        max_alias_expansions=max_alias_expansions,
    )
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


class Topic02ProjectionReferenceRegressionTests(unittest.TestCase):
    def test_aliases_at_limits_feed_exact_reference_projection(self):
        source = "<topic-02-alias-projection>"
        yaml_text = (
            "data_nodes:\n"
            "  - id: &raw_id data.raw\n"
            "  - id: &report_id data.report\n"
            "operations:\n"
            "  - id: op.publish\n"
            "    input_ids: [*report_id]\n"
            "    output_ids: []\n"
            "  - id: op.collect\n"
            "    input_ids: [*raw_id]\n"
            "    output_ids: [*report_id]\n"
        )

        first = compose_projection(
            yaml_text,
            source,
            max_alias_depth=1,
            max_alias_expansions=3,
        )
        second = compose_projection(
            yaml_text,
            source,
            max_alias_depth=1,
            max_alias_expansions=3,
        )
        loaded, validation_diagnostics, projection = first

        self.assertIs(loaded.valid, True)
        self.assertEqual(
            {
                "data_nodes": [
                    {"id": "data.raw"},
                    {"id": "data.report"},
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
        self.assertEqual([], loaded.diagnostics)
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

    def test_depth_rejection_stops_projection_in_source_diagnostic_order(self):
        source = "<topic-02-depth-projection>"
        yaml_text = (
            "data_nodes:\n"
            "  - id: &data_id data.present\n"
            "operations:\n"
            "  - id: op.main\n"
            "    input_ids: [*data_id]\n"
            "    output_ids: []\n"
            "a: &a {value: ok}\n"
            "b: &b\n"
            "  inner: *a\n"
            "c: &c\n"
            "  inner: *b\n"
            "zeta: *c\n"
            "alpha: *c\n"
        )

        first = compose_projection(
            yaml_text,
            source,
            max_alias_depth=2,
            max_alias_expansions=20,
        )
        second = compose_projection(
            yaml_text,
            source,
            max_alias_depth=2,
            max_alias_expansions=20,
        )
        loaded, validation_diagnostics, projection = first

        self.assertIs(loaded.valid, False)
        self.assertIsNone(loaded.document)
        self.assertIsNone(validation_diagnostics)
        self.assertIsNone(projection)
        self.assertEqual(
            [
                (
                    "alias-depth-exceeded",
                    "zeta",
                    "alias depth 3 exceeds limit 2",
                    source,
                    12,
                    7,
                ),
                (
                    "alias-depth-exceeded",
                    "alpha",
                    "alias depth 3 exceeds limit 2",
                    source,
                    13,
                    8,
                ),
            ],
            [diagnostic_values(item) for item in loaded.diagnostics],
        )
        self.assertEqual(first, second)

    def test_alias_backed_missing_references_keep_exact_input_order(self):
        source = "<topic-02-missing-references>"
        yaml_text = (
            "data_nodes:\n"
            "  - id: &known_id data.known\n"
            "operations:\n"
            "  - id: op.z\n"
            "    input_ids: [*known_id, data.missing-z, data.missing-a]\n"
            "    output_ids: []\n"
        )

        first = compose_projection(
            yaml_text,
            source,
            max_alias_depth=1,
            max_alias_expansions=1,
        )
        second = compose_projection(
            yaml_text,
            source,
            max_alias_depth=1,
            max_alias_expansions=1,
        )
        loaded, validation_diagnostics, projection = first

        self.assertIs(loaded.valid, True)
        self.assertEqual([], loaded.diagnostics)
        self.assertEqual(
            "data.known",
            loaded.document["operations"][0]["input_ids"][0],
        )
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
            ],
            [diagnostic_values(item) for item in validation_diagnostics],
        )
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
