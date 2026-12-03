import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR))

from loader import load_project
from projector import project


FIXTURES = SPIKE_DIR / "fixtures"
VALID_FIXTURE = FIXTURES / "shared-operation.yaml"


class ProjectTests(unittest.TestCase):
    def test_shared_operation_projects_once_with_both_slices(self):
        loaded = load_project(VALID_FIXTURE)
        self.assertTrue(loaded.valid)

        first = project(loaded.document)
        second = project(loaded.document)

        self.assertEqual(
            first,
            {
                "operation_tree": [
                    {
                        "id": "op.submit-order",
                        "name": "Submit order",
                        "slice_ids": [
                            "slice.mobile-checkout",
                            "slice.web-checkout",
                        ],
                        "children": [],
                    }
                ],
                "data_flow": {
                    "nodes": [
                        {"id": "data.cart", "name": "Cart", "kind": "data"},
                        {"id": "data.order", "name": "Order", "kind": "data"},
                        {
                            "id": "op.submit-order",
                            "name": "Submit order",
                            "kind": "operation",
                        },
                    ],
                    "edges": [
                        {
                            "source": "data.cart",
                            "target": "op.submit-order",
                            "kind": "input",
                        },
                        {
                            "source": "op.submit-order",
                            "target": "data.order",
                            "kind": "output",
                        },
                    ],
                },
            },
        )
        self.assertEqual(first, second)
        self.assertEqual(json.dumps(first), json.dumps(second))

    def test_tree_and_data_flow_use_stable_id_order(self):
        document = {
            "operations": [
                {
                    "id": "op.z-root",
                    "name": "Z root",
                    "parent_id": None,
                    "input_ids": ["data.z", "data.a"],
                    "output_ids": ["data.shared"],
                },
                {
                    "id": "op.a-child",
                    "name": "A child",
                    "parent_id": "op.z-root",
                    "input_ids": ["data.shared"],
                    "output_ids": ["data.z"],
                },
                {
                    "id": "op.a-root",
                    "name": "A root",
                    "parent_id": None,
                    "input_ids": [],
                    "output_ids": [],
                },
            ],
            "data_nodes": [
                {"id": "data.z", "name": "Z"},
                {"id": "data.shared", "name": "Shared"},
                {"id": "data.a", "name": "A"},
            ],
            "slices": [
                {
                    "id": "slice.z",
                    "name": "Z slice",
                    "operation_ids": ["op.z-root", "op.a-child"],
                },
                {
                    "id": "slice.a",
                    "name": "A slice",
                    "operation_ids": ["op.z-root"],
                },
            ],
        }

        projection = project(document)

        self.assertEqual(
            [operation["id"] for operation in projection["operation_tree"]],
            ["op.a-root", "op.z-root"],
        )
        self.assertEqual(
            [
                child["id"]
                for child in projection["operation_tree"][1]["children"]
            ],
            ["op.a-child"],
        )
        self.assertEqual(
            projection["operation_tree"][1]["slice_ids"],
            ["slice.a", "slice.z"],
        )
        self.assertEqual(
            [node["id"] for node in projection["data_flow"]["nodes"]],
            [
                "data.a",
                "data.shared",
                "data.z",
                "op.a-child",
                "op.a-root",
                "op.z-root",
            ],
        )
        self.assertEqual(
            [
                (edge["source"], edge["target"], edge["kind"])
                for edge in projection["data_flow"]["edges"]
            ],
            [
                ("data.a", "op.z-root", "input"),
                ("data.shared", "op.a-child", "input"),
                ("data.z", "op.z-root", "input"),
                ("op.a-child", "data.z", "output"),
                ("op.z-root", "data.shared", "output"),
            ],
        )

    def test_parent_cycle_is_rejected_instead_of_omitting_operations(self):
        document = {
            "operations": [
                {"id": "op.a", "name": "A", "parent_id": "op.b"},
                {"id": "op.b", "name": "B", "parent_id": "op.a"},
            ],
            "data_nodes": [],
            "slices": [],
        }

        with self.assertRaisesRegex(ValueError, "op.a"):
            project(document)


if __name__ == "__main__":
    unittest.main()
