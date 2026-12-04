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

    def test_invalid_first_draft_has_precise_actionable_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "首次创建项目流程-invalid.json"
        with fixture_path.open(encoding="utf-8") as stream:
            document = json.load(stream)

        self.assertEqual(
            [
                {
                    "code": "invalid_text",
                    "path": "/ideas/0/statement",
                    "message": "想法 'idea.synthetic.first-project' 的 'statement' 必须是非空字符串。",
                }
            ],
            validate_document(document),
        )

    def test_empty_idea_id_has_precise_diagnostic(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "首次创建项目流程-boundary-empty-id.json"
        )
        with fixture_path.open(encoding="utf-8") as stream:
            document = json.load(stream)
        original = copy.deepcopy(document)

        self.assertEqual(
            [
                {
                    "code": "invalid_id",
                    "path": "/ideas/0/id",
                    "message": "想法 /ideas/0 的 'id' 必须是非空字符串。",
                }
            ],
            validate_document(document),
        )
        self.assertEqual(original, document)

    def test_unicode_text_is_accepted_without_modification(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "首次创建项目流程-boundary-unicode.json"
        )
        with fixture_path.open(encoding="utf-8") as stream:
            document = json.load(stream)
        original = copy.deepcopy(document)

        self.assertEqual("idea.synthetic.首次项目-💡", document["ideas"][0]["id"])
        self.assertIn("💡", document["ideas"][0]["statement"])
        self.assertIn("e" + chr(0x301), document["ideas"][0]["statement"])
        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_multiple_diagnostics_have_stable_order(self):
        document = {
            "zeta": "root extra",
            "tasks": [],
            "ideas": [
                {
                    "zeta": "idea extra",
                    "statement": "",
                    "id": "",
                    "alpha": "idea extra",
                }
            ],
            "flows": {},
            "alpha": "root extra",
        }
        reordered_document = json.loads(json.dumps(document, sort_keys=True))
        expected = [
            {
                "code": "missing_required_field",
                "path": "/architecture",
                "message": "根对象缺少必填数组 'architecture'。",
            },
            {
                "code": "invalid_collection",
                "path": "/flows",
                "message": "根字段 'flows' 必须是数组。",
            },
            {
                "code": "unexpected_field",
                "path": "/alpha",
                "message": "根对象不允许额外字段 'alpha'。",
            },
            {
                "code": "unexpected_field",
                "path": "/zeta",
                "message": "根对象不允许额外字段 'zeta'。",
            },
            {
                "code": "invalid_id",
                "path": "/ideas/0/id",
                "message": "想法 /ideas/0 的 'id' 必须是非空字符串。",
            },
            {
                "code": "invalid_text",
                "path": "/ideas/0/statement",
                "message": "想法 /ideas/0 的 'statement' 必须是非空字符串。",
            },
            {
                "code": "unexpected_field",
                "path": "/ideas/0/alpha",
                "message": "想法 /ideas/0 不允许额外字段 'alpha'。",
            },
            {
                "code": "unexpected_field",
                "path": "/ideas/0/zeta",
                "message": "想法 /ideas/0 不允许额外字段 'zeta'。",
            },
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(expected, validate_document(reordered_document))


if __name__ == "__main__":
    unittest.main()
