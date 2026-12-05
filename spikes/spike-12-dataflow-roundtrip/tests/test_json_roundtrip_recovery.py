import json
import socket
import sys
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest import mock

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from json_roundtrip_recovery import RecoveryError, recover_round_trip


class JsonRoundTripRecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "json-roundtrip-recovery.json"
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        cls.cases = {case["name"]: case for case in cls.fixture["cases"]}

    def source_bytes(self, case):
        prefix = bytes.fromhex(case.get("source_hex_prefix", ""))
        return prefix + case["source"].encode("utf-8")

    def call_without_network(self, source):
        forbidden = AssertionError("network access is forbidden")
        with (
            mock.patch.object(socket.socket, "connect", side_effect=forbidden),
            mock.patch.object(socket.socket, "connect_ex", side_effect=forbidden),
        ):
            return recover_round_trip(source)

    def assert_rejected_with_stable_diagnostic(self, case):
        source = self.source_bytes(case)
        snapshot = bytes(source)

        with self.assertRaises(RecoveryError) as caught:
            self.call_without_network(source)
        with self.assertRaises(RecoveryError) as repeated:
            self.call_without_network(source)

        self.assertEqual(source, snapshot)
        self.assertEqual(
            [asdict(diagnostic) for diagnostic in caught.exception.diagnostics],
            [case["expected_rejection"]],
        )
        self.assertEqual(repeated.exception.diagnostics, caught.exception.diagnostics)
        self.assertEqual(str(repeated.exception), str(caught.exception))

    def test_corrupted_utf8_has_stable_classification_and_preserves_local_input(self):
        case = self.cases["corrupted-encoding"]
        with self.assertRaises(UnicodeDecodeError):
            self.source_bytes(case).decode("utf-8")

        self.assert_rejected_with_stable_diagnostic(case)

    def test_duplicate_key_is_rejected_instead_of_last_value_winning(self):
        case = self.cases["duplicate-key"]
        silently_loaded = json.loads(case["source"])
        self.assertEqual(silently_loaded["nodes"][0]["id"], "alias")

        self.assert_rejected_with_stable_diagnostic(case)

    def test_wrong_links_have_stable_classification_and_logical_path(self):
        for name, field in (
            ("wrong-source-link", "source"),
            ("wrong-target-link", "target"),
        ):
            case = self.cases[name]
            document = json.loads(case["source"])
            reference = document["links"][0][field]
            self.assertNotIn(
                reference,
                {node["id"] for node in document["nodes"]},
            )

            with self.subTest(link=field):
                self.assert_rejected_with_stable_diagnostic(case)

    def test_valid_local_bytes_complete_the_round_trip_without_network(self):
        case = self.cases["valid-local-control"]
        source = self.source_bytes(case)
        snapshot = bytes(source)

        result = self.call_without_network(source)
        repeated = self.call_without_network(source)

        self.assertEqual(source, snapshot)
        self.assertEqual(result.document, case["expected_data"])
        self.assertEqual(result.differences, ())
        self.assertEqual(json.loads(result.json_text), case["expected_data"])
        self.assertEqual(repeated, result)


if __name__ == "__main__":
    unittest.main()
