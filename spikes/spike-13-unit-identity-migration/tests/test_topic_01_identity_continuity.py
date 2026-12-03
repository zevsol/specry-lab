import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-01.json"
CONFLICT_FIXTURE_PATH = (
    SPIKE_DIR / "fixtures" / "mutations" / "topic-01-identity-conflicts.json"
)
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_identity_continuity import (
    evaluate_identity_conflicts,
    replay_identity_continuity,
)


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


class Topic01IdentityConflictTest(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads(CONFLICT_FIXTURE_PATH.read_text(encoding="utf-8"))

    def results(self):
        return evaluate_identity_conflicts(self.fixture)

    def result(self, case_id):
        return next(
            result for result in self.results() if result["case_id"] == case_id
        )

    def test_every_conflict_result_matches_the_local_design_table(self):
        results = self.results()

        self.assertEqual(
            [case["case_id"] for case in self.fixture["cases"]],
            [result["case_id"] for result in results],
        )
        for case, result in zip(self.fixture["cases"], results):
            with self.subTest(case_id=case["case_id"]):
                expected = case["expected"]
                observed = {key: result[key] for key in expected}
                self.assertEqual(expected, observed)

    def test_merge_collision_does_not_partially_merge_or_tombstone(self):
        result = self.result("merge-collision")

        self.assertEqual("rejected", result["outcome"])
        self.assertEqual([], result["tombstone_unit_ids"])
        self.assertEqual(
            ["Alpha", "Archive"], result["active_aliases"]["survivor"]
        )
        self.assertEqual(["Beta", "Legacy"], result["active_aliases"]["retiring"])
        self.assertEqual(
            ["independent", "retiring"], result["queries"]["Legacy"]
        )
        self.assertEqual(
            "MERGE_ALIAS_COLLISION", result["diagnostics"][0]["code"]
        )

    def test_tombstone_restore_collision_does_not_partially_restore_aliases(self):
        result = self.result("tombstone-restore-collision")

        self.assertEqual("rejected", result["outcome"])
        self.assertEqual(["retiring"], result["tombstone_unit_ids"])
        self.assertEqual(["survivor"], result["queries"]["Legacy"])
        self.assertEqual([], result["queries"]["OldBeta"])
        self.assertEqual([], result["queries"]["Beta"])
        self.assertEqual(
            "TOMBSTONE_RESTORE_ALIAS_COLLISION",
            result["diagnostics"][0]["code"],
        )

    def test_clean_tombstone_restore_reuses_identifier_and_restores_all_aliases(self):
        result = self.result("tombstone-restore-clean")
        identifier = hashlib.sha256(b"retiring").hexdigest()[:12]

        self.assertEqual("restored", result["outcome"])
        self.assertEqual(identifier, result["identifiers"]["retiring"])
        self.assertEqual([], result["tombstone_unit_ids"])
        self.assertEqual(
            ["retiring", "survivor"], result["active_unit_ids"]
        )
        for alias in ("Beta", "Legacy", "OldBeta"):
            with self.subTest(alias=alias):
                self.assertEqual(["retiring"], result["queries"][alias])
                self.assertEqual([identifier], result["opaque_queries"][alias])
        self.assertEqual(["survivor"], result["queries"]["Retained"])

    def test_historical_alias_conflict_preserves_original_owner(self):
        result = self.result("historical-alias-collision")

        self.assertEqual("rejected", result["outcome"])
        self.assertEqual(["original"], result["queries"]["Search"])
        self.assertEqual(["Finder"], result["active_aliases"]["claimant"])
        self.assertEqual(["Locate", "Search"], result["active_aliases"]["original"])
        self.assertEqual(
            "HISTORICAL_ALIAS_COLLISION", result["diagnostics"][0]["code"]
        )

    def test_historical_alias_same_owner_claim_is_idempotent(self):
        result = self.result("historical-alias-same-owner")

        self.assertEqual("unchanged", result["outcome"])
        self.assertEqual([], result["diagnostics"])
        self.assertEqual(["Locate", "Search"], result["active_aliases"]["original"])
        self.assertEqual(["original"], result["queries"]["Search"])
        self.assertEqual(1, len(result["opaque_queries"]["Search"]))

    def test_conflict_evaluation_is_deterministic_and_does_not_mutate_fixture(self):
        original = copy.deepcopy(self.fixture)

        first = self.results()
        second = self.results()

        self.assertEqual(first, second)
        self.assertEqual(original, self.fixture)


if __name__ == "__main__":
    unittest.main()
