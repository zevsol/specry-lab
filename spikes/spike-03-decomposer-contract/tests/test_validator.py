import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR))

from validator import validate_document

FIXTURES = SPIKE_DIR / "fixtures"


def load_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


class ValidatorFixtureTests(unittest.TestCase):
    def assert_invalid_fixture(self, name):
        document = load_json(FIXTURES / "invalid" / f"{name}.json")
        original = copy.deepcopy(document)
        expected = load_json(FIXTURES / "expected" / f"{name}.json")

        self.assertEqual(expected["diagnostics"], validate_document(document))
        self.assertEqual(original, document)

    def test_valid_multi_phase_fixture_preserves_pending_assumption(self):
        document = load_json(FIXTURES / "valid" / "multi-phase.json")
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)
        assumption = document["architecture"][1]
        self.assertEqual("assumption", assumption["kind"])
        self.assertEqual("pending", assumption["status"])

    def test_missing_id_fixture(self):
        self.assert_invalid_fixture("missing-id")

    def test_dangling_reference_fixture(self):
        self.assert_invalid_fixture("dangling-reference")

    def test_unresolved_assumption_fixture(self):
        self.assert_invalid_fixture("unresolved-assumption")

    def test_missing_assertions_fixture(self):
        self.assert_invalid_fixture("missing-assertions")

    def test_absent_assertions_field_has_same_semantic_diagnostic(self):
        document = load_json(FIXTURES / "valid" / "multi-phase.json")
        del document["tasks"][1]["assertions"]
        expected = load_json(FIXTURES / "expected" / "missing-assertions.json")

        self.assertEqual(expected["diagnostics"], validate_document(document))

    def test_forward_task_dependency_is_not_dangling(self):
        document = load_json(FIXTURES / "valid" / "multi-phase.json")
        document["tasks"].reverse()

        self.assertEqual([], validate_document(document))


if __name__ == "__main__":
    unittest.main()
