import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SPIKE_DIR.parents[1]
SCRIPT_PATH = SPIKE_DIR / "src" / "topic_01_mutations.py"
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-01.json"
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_mutations import OPERATION_COUNT, SEED, UNIT_ID, render_fixture


class Topic01MutationsTest(unittest.TestCase):
    def test_checked_in_fixture_matches_deterministic_render(self):
        self.assertEqual(FIXTURE_PATH.read_bytes(), render_fixture().encode("utf-8"))

    def test_independent_commands_replay_byte_identical_json(self):
        outputs = []
        for hash_seed in ("1", "98765"):
            environment = os.environ.copy()
            environment["PYTHONHASHSEED"] = hash_seed
            environment["PYTHONDONTWRITEBYTECODE"] = "1"
            result = subprocess.run(
                [sys.executable, str(SCRIPT_PATH)],
                cwd=REPO_ROOT,
                env=environment,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, result.returncode, result.stderr.decode("utf-8"))
            self.assertEqual(b"", result.stderr)
            outputs.append(result.stdout)

        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(FIXTURE_PATH.read_bytes(), outputs[0])
        self.assertTrue(outputs[0].endswith(b"\n"))
        self.assertFalse(outputs[0].endswith(b"\n\n"))

    def test_sequence_covers_each_operation_and_preserves_controlled_identity(self):
        fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        operations = fixture["operations"]

        self.assertEqual(130111, SEED)
        self.assertEqual(SEED, fixture["generator"]["seed"])
        self.assertEqual(OPERATION_COUNT, len(operations))
        self.assertEqual(list(range(1, OPERATION_COUNT + 1)), [
            operation["sequence"] for operation in operations
        ])
        self.assertEqual(
            {"rename": 4, "move": 4, "import": 4},
            {
                kind: sum(operation["kind"] == kind for operation in operations)
                for kind in ("rename", "move", "import")
            },
        )
        self.assertEqual("241932906782", fixture["unit"]["identifier"])
        for operation in operations:
            with self.subTest(sequence=operation["sequence"]):
                self.assertEqual(UNIT_ID, operation["unit_id"])
                if operation["kind"] == "import":
                    self.assertEqual(UNIT_ID, operation["source_unit_id"])
                    self.assertEqual(UNIT_ID, operation["target_unit_id"])

    def test_transitions_are_connected_and_avoid_noop_rename_or_move(self):
        fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        display_name = fixture["unit"]["initial_display_name"]
        scope = fixture["unit"]["initial_scope"]

        for operation in fixture["operations"]:
            with self.subTest(sequence=operation["sequence"]):
                if operation["kind"] == "rename":
                    self.assertEqual(display_name, operation["from_display_name"])
                    self.assertNotEqual(
                        operation["from_display_name"],
                        operation["to_display_name"],
                    )
                    display_name = operation["to_display_name"]
                elif operation["kind"] == "move":
                    self.assertEqual(scope, operation["from_scope"])
                    self.assertNotEqual(operation["from_scope"], operation["to_scope"])
                    scope = operation["to_scope"]
                else:
                    self.assertEqual(display_name, operation["target_display_name"])
                    self.assertEqual(scope, operation["target_scope"])


if __name__ == "__main__":
    unittest.main()
