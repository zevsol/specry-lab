import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 首次创建项目流程 import validate_document


class FirstProjectDraftTests(unittest.TestCase):
    def test_valid_first_draft_has_no_diagnostics_and_preserves_input(self):
        fixture_path = SPIKE_DIR / "fixtures" / "首次创建项目流程-valid.json"
        with fixture_path.open(encoding="utf-8") as stream:
            document = json.load(stream)
        original = copy.deepcopy(document)

        diagnostics = validate_document(document)

        self.assertEqual([], diagnostics)
        self.assertEqual(original, document)


if __name__ == "__main__":
    unittest.main()
