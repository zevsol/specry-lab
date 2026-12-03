import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_projection_references import load_and_project


class Topic01ProjectionReferenceRegressionTests(unittest.TestCase):
    def test_forward_references_produce_exact_stable_projection(self):
        yaml_text = (
            "operations:\n"
            "  - id: op.z\n"
            "    input_ids: [data.z, data.a]\n"
            "    output_ids: [data.shared]\n"
            "  - id: op.a\n"
            "    input_ids: [data.shared]\n"
            "    output_ids: [data.z]\n"
            "data_nodes:\n"
            "  - id: data.z\n"
            "  - id: data.shared\n"
            "  - id: data.a\n"
        )

        first = load_and_project(yaml_text, "<topic-01-valid-projection>")
        second = load_and_project(yaml_text, "<topic-01-valid-projection>")

        self.assertIs(first.valid, True)
        self.assertEqual((), first.diagnostics)
        self.assertEqual(
            {
                "data_flow": {
                    "nodes": [
                        {"id": "data.a", "kind": "data"},
                        {"id": "data.shared", "kind": "data"},
                        {"id": "data.z", "kind": "data"},
                        {"id": "op.a", "kind": "operation"},
                        {"id": "op.z", "kind": "operation"},
                    ],
                    "edges": [
                        {
                            "source": "data.a",
                            "target": "op.z",
                            "kind": "input",
                        },
                        {
                            "source": "data.shared",
                            "target": "op.a",
                            "kind": "input",
                        },
                        {
                            "source": "data.z",
                            "target": "op.z",
                            "kind": "input",
                        },
                        {
                            "source": "op.a",
                            "target": "data.z",
                            "kind": "output",
                        },
                        {
                            "source": "op.z",
                            "target": "data.shared",
                            "kind": "output",
                        },
                    ],
                }
            },
            first.projection,
        )
        self.assertEqual(first, second)

    def test_duplicate_keys_stop_projection_in_source_diagnostic_order(self):
        source = "<topic-01-duplicate-projection>"
        yaml_text = (
            "operations:\n"
            "  - id: op.z\n"
            "    input_ids: [data.a]\n"
            "    input_ids: [data.a]\n"
            "    output_ids: []\n"
            "  - id: op.a\n"
            "    input_ids: []\n"
            "    output_ids: [data.a]\n"
            "    output_ids: [data.a]\n"
            "data_nodes:\n"
            "  - id: data.a\n"
        )

        first = load_and_project(yaml_text, source)
        second = load_and_project(yaml_text, source)

        self.assertIs(first.valid, False)
        self.assertIsNone(first.projection)
        self.assertEqual(
            [
                (
                    "duplicate-mapping-key",
                    "operations[0].input_ids",
                    4,
                    5,
                    "duplicate mapping key 'input_ids' at "
                    "operations[0].input_ids; first defined at "
                    "<topic-01-duplicate-projection>:3:5",
                ),
                (
                    "duplicate-mapping-key",
                    "operations[1].output_ids",
                    9,
                    5,
                    "duplicate mapping key 'output_ids' at "
                    "operations[1].output_ids; first defined at "
                    "<topic-01-duplicate-projection>:8:5",
                ),
            ],
            [
                (item.code, item.path, item.line, item.column, item.message)
                for item in first.diagnostics
            ],
        )
        self.assertEqual(first, second)

    def test_missing_references_stop_projection_in_reference_path_order(self):
        source = "<topic-01-missing-references>"
        yaml_text = (
            "operations:\n"
            "  - id: op.z\n"
            "    input_ids: [data.missing-z, data.missing-a]\n"
            "    output_ids: []\n"
            "data_nodes: []\n"
        )

        first = load_and_project(yaml_text, source)
        second = load_and_project(yaml_text, source)

        self.assertIs(first.valid, False)
        self.assertIsNone(first.projection)
        self.assertEqual(
            [
                (
                    "operations[0].input_ids[0]",
                    "missing data node ID 'data.missing-z' referenced by 'op.z'",
                ),
                (
                    "operations[0].input_ids[1]",
                    "missing data node ID 'data.missing-a' referenced by 'op.z'",
                ),
            ],
            [(item.path, item.message) for item in first.diagnostics],
        )
        self.assertEqual(
            ["missing-reference", "missing-reference"],
            [item.code for item in first.diagnostics],
        )
        self.assertEqual([source, source], [item.source for item in first.diagnostics])
        self.assertEqual([(None, None), (None, None)], [
            (item.line, item.column) for item in first.diagnostics
        ])
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
