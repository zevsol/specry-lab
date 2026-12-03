import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-01.json"
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_identity_continuity import replay_identity_continuity


class Topic01IdentityContinuityTest(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        self.identifier = self.fixture["unit"]["identifier"]

    def replay(self):
        return replay_identity_continuity(
            self.fixture,
            reference_ids=("readme", "roadmap"),
        )

    def test_every_rename_keeps_each_reference_target_unique(self):
        result = self.replay()
        renames = [
            step for step in result["steps"] if step["kind"] == "rename"
        ]

        self.assertEqual(4, len(renames))
        self.assertEqual(self.identifier, result["identifier"])
        for step in renames:
            for reference_id, reference in step["references"].items():
                with self.subTest(
                    sequence=step["sequence"],
                    reference_id=reference_id,
                ):
                    self.assertEqual(step["display_name"], reference["alias"])
                    self.assertEqual((self.identifier,), reference["targets"])
            for alias, targets in step["alias_targets"].items():
                with self.subTest(sequence=step["sequence"], alias=alias):
                    self.assertEqual((self.identifier,), targets)

    def test_first_rename_retains_old_alias_and_updates_references(self):
        step = self.replay()["steps"][0]

        self.assertEqual("rename", step["kind"])
        self.assertEqual("Locate", step["display_name"])
        self.assertEqual(("Search", "Locate"), step["aliases"])
        self.assertEqual({
            "Search": (self.identifier,),
            "Locate": (self.identifier,),
        }, step["alias_targets"])
        self.assertEqual({
            "readme": {"alias": "Locate", "targets": (self.identifier,)},
            "roadmap": {"alias": "Locate", "targets": (self.identifier,)},
        }, step["references"])

    def test_rename_back_to_initial_alias_does_not_duplicate_target(self):
        step = self.replay()["steps"][9]

        self.assertEqual(10, step["sequence"])
        self.assertEqual("Search", step["display_name"])
        self.assertEqual(
            ("Search", "Locate", "Finder", "Lookup"),
            step["aliases"],
        )
        self.assertEqual((self.identifier,), step["alias_targets"]["Search"])
        self.assertEqual(4, len(step["alias_targets"]))
        for reference in step["references"].values():
            self.assertEqual("Search", reference["alias"])
            self.assertEqual((self.identifier,), reference["targets"])

    def test_move_and_import_steps_preserve_identity_and_references(self):
        result = self.replay()
        non_renames = [
            step for step in result["steps"] if step["kind"] != "rename"
        ]

        self.assertEqual(8, len(non_renames))
        for step in non_renames:
            with self.subTest(sequence=step["sequence"], kind=step["kind"]):
                self.assertEqual(self.identifier, step["identifier"])
                for reference in step["references"].values():
                    self.assertEqual((self.identifier,), reference["targets"])
                for targets in step["alias_targets"].values():
                    self.assertEqual((self.identifier,), targets)

    def test_replay_is_deterministic_and_does_not_mutate_fixture(self):
        original = copy.deepcopy(self.fixture)

        first = self.replay()
        second = self.replay()

        self.assertEqual(first, second)
        self.assertEqual(original, self.fixture)


if __name__ == "__main__":
    unittest.main()
