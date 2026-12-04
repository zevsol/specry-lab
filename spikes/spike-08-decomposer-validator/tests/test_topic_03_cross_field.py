import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_03_cross_field import validate_document


class Topic03CrossFieldTests(unittest.TestCase):
    def load_fixture(self, name):
        fixture_path = SPIKE_DIR / "fixtures" / name
        with fixture_path.open(encoding="utf-8") as fixture_file:
            return json.load(fixture_file)

    def test_unique_ids_and_valid_graph_return_no_diagnostics(self):
        document = self.load_fixture("topic-03-cross-field-valid.json")
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_cross_field_errors_point_to_triggering_fields(self):
        document = self.load_fixture("topic-03-cross-field-invalid.json")
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "dangling_reference",
                "path": "/architecture/0/ideaRefs/0",
                "message": (
                    "架构记录 'architecture.synthetic.unique' 的来源想法 "
                    "'idea.synthetic.missing-source' 不存在。"
                ),
            },
            {
                "code": "duplicate_unit_id",
                "path": "/tasks/0/id",
                "message": (
                    "unit ID 'flow.synthetic.unique' 重复，"
                    "首次定义位于 /flows/0/id。"
                ),
            },
            {
                "code": "dangling_reference",
                "path": "/tasks/1/dependsOn/0",
                "message": (
                    "任务 'task.synthetic.unique-follow-up' 的依赖 "
                    "'task.synthetic.missing-prerequisite' 不存在。"
                ),
            },
        ]

        diagnostics = validate_document(document)

        self.assertEqual(expected, diagnostics)
        self.assertEqual(
            [
                "/architecture/0/ideaRefs/0",
                "/tasks/0/id",
                "/tasks/1/dependsOn/0",
            ],
            [diagnostic["path"] for diagnostic in diagnostics],
        )
        self.assertEqual(original, document)

    def test_forward_dependency_remains_valid_when_task_order_is_reversed(self):
        document = self.load_fixture("topic-03-cross-field-valid.json")
        document["tasks"].reverse()
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_non_object_root_diagnostic_is_not_duplicated(self):
        document = []
        expected = [
            {
                "code": "invalid_document",
                "path": "",
                "message": "拆解契约根值必须是对象。",
            }
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual([], document)


if __name__ == "__main__":
    unittest.main()
