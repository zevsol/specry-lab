import copy
import json
from pathlib import Path
import sys
import unicodedata
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 引用目标存在性 import validate_document


class ReferenceTargetExistenceTests(unittest.TestCase):
    def setUp(self):
        fixture_path = SPIKE_DIR / "fixtures" / "引用目标存在性-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            self.valid_document = json.load(fixture_file)

    def assert_single_dangling_reference(
        self, collection, field, missing_id, expected_path, expected_message
    ):
        document = copy.deepcopy(self.valid_document)
        document[collection][0][field] = [missing_id]
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "dangling_reference",
                "path": expected_path,
                "message": expected_message,
            }
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_valid_document_returns_no_diagnostics_without_mutation(self):
        document = copy.deepcopy(self.valid_document)
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_missing_idea_target_has_exact_stable_diagnostic(self):
        self.assert_single_dangling_reference(
            "architecture",
            "ideaRefs",
            "idea.synthetic.missing",
            "/architecture/0/ideaRefs/0",
            "架构记录 'architecture.synthetic.refs' 的来源想法 "
            "'idea.synthetic.missing' 不存在。",
        )

    def test_missing_architecture_target_has_exact_stable_diagnostic(self):
        self.assert_single_dangling_reference(
            "flows",
            "architectureRefs",
            "architecture.synthetic.missing",
            "/flows/0/architectureRefs/0",
            "流程 'flow.synthetic.refs' 的架构引用 "
            "'architecture.synthetic.missing' 不存在。",
        )

    def test_missing_flow_target_has_exact_stable_diagnostic(self):
        self.assert_single_dangling_reference(
            "tasks",
            "flowRefs",
            "flow.synthetic.missing",
            "/tasks/0/flowRefs/0",
            "任务 'task.synthetic.refs' 的流程引用 "
            "'flow.synthetic.missing' 不存在。",
        )

    def test_null_reference_is_invalid_instead_of_a_missing_target(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "引用目标存在性-boundary-null.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "invalid_reference",
                "path": "/architecture/0/ideaRefs/0",
                "message": (
                    "架构记录 'architecture.synthetic.refs' 的来源想法"
                    "必须是非空字符串 ID。"
                ),
            }
        ]

        self.assertIsNone(document["architecture"][0]["ideaRefs"][0])
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_empty_reference_is_invalid_instead_of_a_missing_target(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "引用目标存在性-boundary-empty.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "invalid_reference",
                "path": "/flows/0/architectureRefs/0",
                "message": (
                    "流程 'flow.synthetic.refs' 的架构引用必须是非空字符串 ID。"
                ),
            }
        ]

        self.assertEqual("", document["flows"][0]["architectureRefs"][0])
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_unicode_references_use_exact_equality_without_normalization(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "引用目标存在性-boundary-unicode.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)
        composed_id = document["ideas"][0]["id"]
        exact_reference = document["architecture"][0]["ideaRefs"][0]
        decomposed_reference = document["architecture"][0]["ideaRefs"][1]
        expected = [
            {
                "code": "dangling_reference",
                "path": "/architecture/0/ideaRefs/1",
                "message": (
                    "架构记录 'architecture.synthetic.refs' 的来源想法 "
                    f"'{decomposed_reference}' 不存在。"
                ),
            }
        ]

        self.assertEqual("idea.\u00e9.雪.🧪", composed_id)
        self.assertEqual(composed_id, exact_reference)
        self.assertEqual("idea.e\u0301.雪.🧪", decomposed_reference)
        self.assertNotEqual(composed_id, decomposed_reference)
        self.assertEqual(
            unicodedata.normalize("NFC", composed_id),
            unicodedata.normalize("NFC", decomposed_reference),
        )
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_invalid_fixture_returns_exact_stable_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "引用目标存在性-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "dangling_reference",
                "path": "/architecture/0/ideaRefs/0",
                "message": (
                    "架构记录 'architecture.synthetic.refs' 的来源想法 "
                    "'idea.synthetic.missing' 不存在。"
                ),
            }
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_multiple_diagnostics_are_sorted_by_path_with_exact_messages(self):
        document = copy.deepcopy(self.valid_document)
        document["architecture"][0]["ideaRefs"] = [
            "idea.synthetic.missing.b",
            "idea.synthetic.missing.a",
        ]
        document["flows"][0]["architectureRefs"] = [
            "architecture.synthetic.missing"
        ]
        document["tasks"][0]["flowRefs"] = ["flow.synthetic.missing"]
        reverse_document = dict(reversed(list(copy.deepcopy(document).items())))
        original = copy.deepcopy(document)
        reverse_original = copy.deepcopy(reverse_document)
        expected = [
            {
                "code": "dangling_reference",
                "path": "/architecture/0/ideaRefs/0",
                "message": (
                    "架构记录 'architecture.synthetic.refs' 的来源想法 "
                    "'idea.synthetic.missing.b' 不存在。"
                ),
            },
            {
                "code": "dangling_reference",
                "path": "/architecture/0/ideaRefs/1",
                "message": (
                    "架构记录 'architecture.synthetic.refs' 的来源想法 "
                    "'idea.synthetic.missing.a' 不存在。"
                ),
            },
            {
                "code": "dangling_reference",
                "path": "/flows/0/architectureRefs/0",
                "message": (
                    "流程 'flow.synthetic.refs' 的架构引用 "
                    "'architecture.synthetic.missing' 不存在。"
                ),
            },
            {
                "code": "dangling_reference",
                "path": "/tasks/0/flowRefs/0",
                "message": (
                    "任务 'task.synthetic.refs' 的流程引用 "
                    "'flow.synthetic.missing' 不存在。"
                ),
            },
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(expected, validate_document(reverse_document))
        self.assertEqual(original, document)
        self.assertEqual(reverse_original, reverse_document)


if __name__ == "__main__":
    unittest.main()
