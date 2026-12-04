import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-01-end-to-end.json"
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_end_to_end import replay_end_to_end


class Topic01EndToEndTest(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        self.identifier = self.fixture["expected"]["identifier"]

    def replay(self):
        return replay_end_to_end(self.fixture)

    def states(self, result):
        return [result["initial"], *(step["state"] for step in result["steps"])]

    def test_operation_sequence_covers_apply_and_reverse_order_undo(self):
        operations = self.fixture["operations"]

        self.assertEqual(
            ["import", "migrate", "reference_update", "undo", "undo", "undo"],
            [operation["kind"] for operation in operations],
        )
        self.assertEqual(
            [3, 2, 1],
            [
                operation["undoes_sequence"]
                for operation in operations
                if operation["kind"] == "undo"
            ],
        )

    def test_every_state_matches_the_synthetic_contract(self):
        result = self.replay()

        self.assertEqual(self.fixture["expected"]["states"], self.states(result))
        self.assertEqual(self.states(result)[-1], result["final"])

    def test_import_migrate_and_reference_update_keep_one_identity(self):
        states = self.states(self.replay())

        self.assertIsNone(states[0]["unit"])
        for state in states[1:6]:
            self.assertEqual(self.identifier, state["unit"]["identifier"])
        self.assertEqual(["Search"], states[1]["unit"]["aliases"])
        self.assertEqual("Lookup", states[2]["unit"]["display_name"])
        self.assertEqual("archive", states[2]["unit"]["scope"])
        self.assertEqual(["Search", "Lookup"], states[2]["unit"]["aliases"])
        for reference in states[2]["references"].values():
            self.assertEqual("Search", reference["alias"])
            self.assertEqual([self.identifier], reference["targets"])
        for reference in states[3]["references"].values():
            self.assertEqual("Lookup", reference["alias"])
            self.assertEqual([self.identifier], reference["targets"])

    def test_undo_restores_identity_and_references_at_each_step(self):
        states = self.states(self.replay())

        self.assertEqual(states[2], states[4])
        self.assertEqual(states[1], states[5])
        self.assertEqual(states[0], states[6])
        self.assertIsNone(states[6]["unit"])
        self.assertEqual(
            {
                "readme": {
                    "unit_id": "search",
                    "alias": "Search",
                    "targets": [],
                },
                "roadmap": {
                    "unit_id": "search",
                    "alias": "Search",
                    "targets": [],
                },
            },
            states[6]["references"],
        )

    def test_replay_is_deterministic_and_does_not_mutate_fixture(self):
        original = copy.deepcopy(self.fixture)

        first = self.replay()
        second = self.replay()

        self.assertEqual(first, second)
        self.assertEqual(original, self.fixture)


if __name__ == "__main__":
    unittest.main()
