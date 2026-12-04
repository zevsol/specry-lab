import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_cross_field import validate_document


class Topic01CrossFieldTests(unittest.TestCase):
    def load_fixture(self, name):
        fixture_path = SPIKE_DIR / "fixtures" / name
        with fixture_path.open(encoding="utf-8") as fixture_file:
            return json.load(fixture_file)

    def test_valid_graph_and_strict_root_return_no_diagnostics(self):
        document = self.load_fixture("topic-01-cross-field-valid.json")
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_root_reference_and_dependency_errors_point_to_triggering_fields(self):
        document = self.load_fixture("topic-01-cross-field-invalid.json")
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "unknown_root_property",
                "path": "/unexpected",
                "message": "根对象不允许额外属性 unexpected。",
            },
            {
                "code": "dangling_reference",
                "path": "/architecture/0/ideaRefs/0",
                "message": (
                    "架构记录 'decision.synthetic.local-only' 的来源想法 "
                    "'idea.synthetic.missing-source' 不存在。"
                ),
            },
            {
                "code": "dangling_reference",
                "path": "/tasks/1/dependsOn/0",
                "message": (
                    "任务 'task.synthetic.render-digest' 的依赖 "
                    "'task.synthetic.missing-prerequisite' 不存在。"
                ),
            },
        ]

        diagnostics = validate_document(document)

        self.assertEqual(expected, diagnostics)
        self.assertEqual(
            [
                "/unexpected",
                "/architecture/0/ideaRefs/0",
                "/tasks/1/dependsOn/0",
            ],
            [diagnostic["path"] for diagnostic in diagnostics],
        )
        self.assertEqual(original, document)

    def test_forward_dependency_remains_valid_with_strict_root_validation(self):
        document = self.load_fixture("topic-01-cross-field-valid.json")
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
