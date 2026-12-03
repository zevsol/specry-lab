import importlib
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

load_alias_document = importlib.import_module(
    "alias_深度与展开上限"
).load_document
from topic_01_projection_references import project_document, validate_document
from topic_02_boundary_combinations import load_and_project


FIXTURE_PATH = SPIKE_DIR / "fixtures" / "topic-02-vertical.json"


def diagnostic_dict(diagnostic):
    return {
        "code": diagnostic.code,
        "path": diagnostic.path,
        "message": diagnostic.message,
        "source": diagnostic.source,
        "line": diagnostic.line,
        "column": diagnostic.column,
    }


def run_vertical(fixture):
    source = fixture["source"]
    limits = fixture["limits"]
    loaded = load_alias_document(
        fixture["yaml"],
        source,
        max_alias_depth=limits["max_alias_depth"],
        max_alias_expansions=limits["max_alias_expansions"],
    )
    load_output = {
        "valid": loaded.valid,
        "document": loaded.document,
        "diagnostics": [
            diagnostic_dict(diagnostic) for diagnostic in loaded.diagnostics
        ],
    }
    if not loaded.valid:
        return {
            "load": load_output,
            "validation": None,
            "projection": None,
        }

    validation_diagnostics = validate_document(loaded.document, source)
    validation_output = {
        "valid": not validation_diagnostics,
        "diagnostics": [
            diagnostic_dict(diagnostic) for diagnostic in validation_diagnostics
        ],
    }
    if validation_diagnostics:
        return {
            "load": load_output,
            "validation": validation_output,
            "projection": None,
        }

    return {
        "load": load_output,
        "validation": validation_output,
        "projection": project_document(loaded.document),
    }


class Topic02VerticalScenarioTests(unittest.TestCase):
    def test_one_fixture_replays_load_validation_and_projection(self):
        fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        self.assertEqual({"source", "yaml", "limits"}, set(fixture))

        first = run_vertical(fixture)
        second = run_vertical(fixture)

        self.assertEqual(
            {
                "load": {
                    "valid": True,
                    "document": {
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
                    "diagnostics": [],
                },
                "validation": {"valid": True, "diagnostics": []},
                "projection": {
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
            },
            first,
        )
        self.assertEqual(first, second)
        self.assertEqual(
            json.dumps(first, ensure_ascii=False, sort_keys=True),
            json.dumps(second, ensure_ascii=False, sort_keys=True),
        )

        composed = load_and_project(fixture["yaml"], fixture["source"])
        self.assertIs(composed.valid, True)
        self.assertEqual((), composed.diagnostics)
        self.assertEqual(first["projection"], composed.projection)


if __name__ == "__main__":
    unittest.main()
