import json
import sys
import unittest
from pathlib import Path

import yaml

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from json_multiformat_roundtrip import round_trip


class JsonReferenceConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "json-reference-consistency.json"
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

    def build_trace(self, document):
        units = {unit["id"]: unit for unit in document["units"]}
        nodes = {node["id"]: node for node in document["nodes"]}
        links = {link["id"]: link for link in document["links"]}
        self.assertEqual(len(units), len(document["units"]))
        self.assertEqual(len(nodes), len(document["nodes"]))
        self.assertEqual(len(links), len(document["links"]))

        unit_to_nodes = {unit_id: [] for unit_id in sorted(units)}
        node_to_unit = {}
        for node_id in sorted(nodes):
            unit_id = nodes[node_id]["unit_id"]
            self.assertIn(unit_id, units)
            unit_to_nodes[unit_id].append(node_id)
            node_to_unit[node_id] = unit_id

        node_to_source_links = {node_id: [] for node_id in sorted(nodes)}
        source_link_traces = []
        for link_id in sorted(links):
            link = links[link_id]
            source_node = nodes[link["source"]]
            target_node = nodes[link["target"]]
            source_unit_id = source_node["unit_id"]
            target_unit_id = target_node["unit_id"]
            self.assertIn(source_unit_id, units)
            self.assertIn(target_unit_id, units)
            self.assertIn(source_node["id"], unit_to_nodes[source_unit_id])
            self.assertIn(target_node["id"], unit_to_nodes[target_unit_id])
            node_to_source_links[source_node["id"]].append(link_id)
            source_link_traces.append(
                {
                    "link_id": link_id,
                    "source_node_id": source_node["id"],
                    "source_unit_id": source_unit_id,
                    "target_node_id": target_node["id"],
                    "target_unit_id": target_unit_id,
                }
            )

        return {
            "unit_to_nodes": unit_to_nodes,
            "node_to_unit": node_to_unit,
            "node_to_source_links": node_to_source_links,
            "source_link_traces": source_link_traces,
        }

    def test_unit_node_and_source_link_trace_survives_every_format(self):
        result = round_trip(self.fixture["source"])
        markdown_prefix = "# Dataflow document\n\n```yaml\n"
        markdown_suffix = "```\n"
        self.assertTrue(result.markdown_text.startswith(markdown_prefix))
        self.assertTrue(result.markdown_text.endswith(markdown_suffix))
        markdown_payload = result.markdown_text[
            len(markdown_prefix) : -len(markdown_suffix)
        ]
        stages = {
            "JSON input": json.loads(self.fixture["source"]),
            "YAML": yaml.safe_load(result.yaml_text),
            "Markdown fenced YAML": yaml.safe_load(markdown_payload),
            "JSON output": json.loads(result.json_text),
        }

        for format_name, document in stages.items():
            with self.subTest(format=format_name):
                self.assertEqual(document, stages["JSON input"])
                self.assertEqual(
                    self.build_trace(document),
                    self.fixture["expected_trace"],
                )

        self.assertEqual(result.document, stages["Markdown fenced YAML"])
        self.assertEqual(result.differences, ())
        self.assertEqual(round_trip(self.fixture["source"]), result)


if __name__ == "__main__":
    unittest.main()
