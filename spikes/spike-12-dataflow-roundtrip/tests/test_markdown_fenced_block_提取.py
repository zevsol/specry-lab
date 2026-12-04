import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from markdown_fenced_block_提取 import extract_fenced_blocks


class MarkdownFencedBlockExtractionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "markdown-fenced-block-提取-valid.json"
        )
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

    def extract_without_network(self, source):
        forbidden = AssertionError("network access is forbidden")
        with (
            mock.patch.object(socket.socket, "connect", side_effect=forbidden),
            mock.patch.object(socket.socket, "connect_ex", side_effect=forbidden),
        ):
            return extract_fenced_blocks(source)

    def test_valid_fixture_preserves_all_blocks_payload_locations_and_input(self):
        source = self.fixture["source"]
        snapshot = source[:]
        expected = tuple(self.fixture["expected"])

        result = self.extract_without_network(source)
        repeated = self.extract_without_network(source)

        self.assertEqual(result, expected)
        self.assertEqual(repeated, result)
        self.assertEqual(source, snapshot)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["info"], "text")
        self.assertEqual(result[0]["content"], "ignore\n")
        self.assertEqual(result[1]["content"], "nodes:\n  - id: 雪\n")
        self.assertEqual(
            [(block["start_line"], block["end_line"]) for block in result],
            [(3, 5), (7, 10)],
        )


if __name__ == "__main__":
    unittest.main()
