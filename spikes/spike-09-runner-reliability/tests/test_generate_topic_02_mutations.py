import importlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
mutations = importlib.import_module("generate_topic_02_mutations")
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-02.json"
GENERATOR_PATH = SPIKE_DIR / "src" / "generate_topic_02_mutations.py"


class Topic02MutationTests(unittest.TestCase):
    def test_same_seed_produces_identical_sequences(self):
        first = mutations.generate_request_sequence()
        replay = mutations.generate_request_sequence()

        self.assertEqual(mutations.SEED, first["seed"])
        self.assertEqual(first, replay)
        self.assertEqual(mutations.render_fixture(first), mutations.render_fixture(replay))

    def test_checked_in_fixture_matches_deterministic_rendering(self):
        expected = mutations.render_fixture(mutations.generate_request_sequence()).encode(
            "utf-8"
        )

        self.assertEqual(expected, FIXTURE_PATH.read_bytes())
        self.assertEqual(
            mutations.generate_request_sequence(),
            json.loads(FIXTURE_PATH.read_text(encoding="utf-8")),
        )

    def test_sequence_mixes_success_cancellation_timeout_and_retry(self):
        requests = mutations.generate_request_sequence()["requests"]

        self.assertEqual(5, len(requests))
        self.assertEqual(4, len({request["request_id"] for request in requests}))
        self.assertEqual(
            {"succeeded": 2, "cancelled": 1, "timed_out": 2},
            {
                outcome: sum(
                    request["planned_outcome"] == outcome for request in requests
                )
                for outcome in ("succeeded", "cancelled", "timed_out")
            },
        )

        retry_indexes = [
            index for index, request in enumerate(requests) if request["attempt"] > 1
        ]
        self.assertEqual(1, len(retry_indexes))
        retry_index = retry_indexes[0]
        retry = requests[retry_index]
        initial = requests[retry_index - 1]
        self.assertEqual(2, retry["attempt"])
        self.assertEqual("succeeded", retry["planned_outcome"])
        self.assertEqual(1, initial["attempt"])
        self.assertEqual("timed_out", initial["planned_outcome"])
        self.assertEqual(initial["request_id"], retry["request_id"])
        self.assertEqual(initial["idempotency_key"], retry["idempotency_key"])
        self.assertNotEqual(initial["run_id"], retry["run_id"])

    def test_cli_repeatedly_generates_byte_identical_fixture(self):
        expected = FIXTURE_PATH.read_bytes()
        with tempfile.TemporaryDirectory(dir=SPIKE_DIR / "tests") as temporary_dir:
            output = Path(temporary_dir) / "topic-02.json"
            for _ in range(2):
                completed = subprocess.run(
                    [
                        sys.executable,
                        str(GENERATOR_PATH),
                        "--output",
                        str(output),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual("", completed.stdout)
                self.assertEqual("", completed.stderr)
                self.assertEqual(expected, output.read_bytes())


if __name__ == "__main__":
    unittest.main()
