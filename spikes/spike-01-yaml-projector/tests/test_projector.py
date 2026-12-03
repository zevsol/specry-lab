import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR))

from loader import load_project
from projector import project, query_impact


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

    def test_impact_query_covers_direct_slices_and_transitive_downstream_nodes(self):
        document = {
            "operations": [
                {
                    "id": "op.submit-order",
                    "name": "Submit order",
                    "parent_id": None,
                    "input_ids": ["data.cart"],
                    "output_ids": ["data.order"],
                },
                {
                    "id": "op.fulfill-order",
                    "name": "Fulfill order",
                    "parent_id": None,
                    "input_ids": ["data.order"],
                    "output_ids": ["data.shipment"],
                },
            ],
            "data_nodes": [
                {"id": "data.cart", "name": "Cart"},
                {"id": "data.order", "name": "Order"},
                {"id": "data.shipment", "name": "Shipment"},
            ],
            "slices": [
                {
                    "id": "slice.web-checkout",
                    "name": "Web checkout",
                    "operation_ids": ["op.submit-order"],
                },
                {
                    "id": "slice.mobile-checkout",
                    "name": "Mobile checkout",
                    "operation_ids": ["op.submit-order"],
                },
                {
                    "id": "slice.fulfillment",
                    "name": "Fulfillment",
                    "operation_ids": ["op.fulfill-order"],
                },
            ],
        }

        first = query_impact(document, "op.submit-order")
        second = query_impact(document, "op.submit-order")

        self.assertEqual(first, second)
        self.assertEqual(first["changed_operation_id"], "op.submit-order")
        self.assertEqual(
            first["direct_slices"],
            [
                {"id": "slice.mobile-checkout", "name": "Mobile checkout"},
                {"id": "slice.web-checkout", "name": "Web checkout"},
            ],
        )
        self.assertEqual(
            first["downstream_nodes"],
            [
                {"id": "data.order", "name": "Order", "kind": "data"},
                {
                    "id": "data.shipment",
                    "name": "Shipment",
                    "kind": "data",
                },
                {
                    "id": "op.fulfill-order",
                    "name": "Fulfill order",
                    "kind": "operation",
                },
            ],
        )
        self.assertEqual(
            first["relations"],
            {
                "direct_slices": {
                    "kind": "explicit",
                    "source": "slices[].operation_ids",
                },
                "downstream_nodes": {
                    "kind": "derived",
                    "source": "operations[].input_ids/output_ids",
                },
            },
        )
        self.assertEqual(len(first["limitations"]), 2)

    def test_impact_query_rejects_unknown_changed_operation(self):
        loaded = load_project(VALID_FIXTURE)
        self.assertTrue(loaded.valid)

        with self.assertRaisesRegex(ValueError, "op.unknown"):
            query_impact(loaded.document, "op.unknown")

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
