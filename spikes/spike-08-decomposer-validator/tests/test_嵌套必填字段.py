import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 嵌套必填字段 import validate_document


class NestedRequiredFieldsTests(unittest.TestCase):
    def setUp(self):
        fixture_path = SPIKE_DIR / "fixtures" / "嵌套必填字段-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            self.valid_document = json.load(fixture_file)

    def assert_single_missing_field_diagnostic(self, document, code, path, message):
        original = copy.deepcopy(document)
        expected = [{"code": code, "path": path, "message": message}]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_valid_document_returns_no_diagnostics_without_mutation(self):
        document = copy.deepcopy(self.valid_document)
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_null_nested_assertion_expected_is_invalid_text(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "嵌套必填字段-boundary-null.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "invalid_text",
                "path": "/tasks/0/assertions/0/expected",
                "message": (
                    "任务 'task.synthetic.nested' 的验收断言 "
                    "/tasks/0/assertions/0 的 'expected' 必须是非空字符串。"
                ),
            }
        ]

        self.assertIsNone(document["tasks"][0]["assertions"][0]["expected"])
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_empty_nested_assertion_description_is_invalid_text(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "嵌套必填字段-boundary-empty.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "invalid_text",
                "path": "/tasks/0/assertions/0/description",
                "message": (
                    "任务 'task.synthetic.nested' 的验收断言 "
                    "/tasks/0/assertions/0 的 'description' 必须是非空字符串。"
                ),
            }
        ]

        self.assertEqual("", document["tasks"][0]["assertions"][0]["description"])
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_unicode_nested_assertion_expected_is_accepted_without_mutation(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "嵌套必填字段-boundary-unicode.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)

        self.assertEqual(
            "检查通过：雪 結果 / ~",
            document["tasks"][0]["assertions"][0]["expected"],
        )
        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_missing_idea_id_uses_stable_specialized_diagnostic(self):
        document = copy.deepcopy(self.valid_document)
        del document["ideas"][0]["id"]

        self.assert_single_missing_field_diagnostic(
            document,
            "missing_id",
            "/ideas/0/id",
            "想法 /ideas/0 缺少必填字段 'id'。",
        )

    def test_missing_architecture_kind_is_located(self):
        document = copy.deepcopy(self.valid_document)
        del document["architecture"][0]["kind"]

        self.assert_single_missing_field_diagnostic(
            document,
            "missing_required_field",
            "/architecture/0/kind",
            "架构记录 'architecture.synthetic.nested' 缺少必填字段 'kind'。",
        )

    def test_missing_nested_assertion_expected_is_located(self):
        document = copy.deepcopy(self.valid_document)
        del document["tasks"][0]["assertions"][0]["expected"]

        self.assert_single_missing_field_diagnostic(
            document,
            "missing_required_field",
            "/tasks/0/assertions/0/expected",
            "任务 'task.synthetic.nested' 的验收断言 /tasks/0/assertions/0 缺少必填字段 'expected'。",
        )

    def test_missing_task_assertions_is_located(self):
        document = copy.deepcopy(self.valid_document)
        del document["tasks"][0]["assertions"]

        self.assert_single_missing_field_diagnostic(
            document,
            "missing_acceptance_assertions",
            "/tasks/0/assertions",
            "任务 'task.synthetic.nested' 至少需要一项验收断言。",
        )

    def test_missing_field_diagnostics_are_sorted_by_path(self):
        document = copy.deepcopy(self.valid_document)
        del document["tasks"][0]["assertions"][0]["expected"]
        del document["flows"][0]["description"]
        del document["architecture"][0]["kind"]
        del document["ideas"][0]["statement"]
        reverse_document = dict(reversed(list(copy.deepcopy(document).items())))
        original = copy.deepcopy(document)
        reverse_original = copy.deepcopy(reverse_document)
        expected = [
            {
                "code": "missing_required_field",
                "path": "/architecture/0/kind",
                "message": "架构记录 'architecture.synthetic.nested' 缺少必填字段 'kind'。",
            },
            {
                "code": "missing_required_field",
                "path": "/flows/0/description",
                "message": "流程 'flow.synthetic.nested' 缺少必填字段 'description'。",
            },
            {
                "code": "missing_required_field",
                "path": "/ideas/0/statement",
                "message": "想法 'idea.synthetic.nested' 缺少必填字段 'statement'。",
            },
            {
                "code": "missing_required_field",
                "path": "/tasks/0/assertions/0/expected",
                "message": "任务 'task.synthetic.nested' 的验收断言 /tasks/0/assertions/0 缺少必填字段 'expected'。",
            },
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(expected, validate_document(reverse_document))
        self.assertEqual(original, document)
        self.assertEqual(reverse_original, reverse_document)


if __name__ == "__main__":
    unittest.main()
