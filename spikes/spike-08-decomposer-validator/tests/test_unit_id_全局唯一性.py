import copy
import json
from pathlib import Path
import sys
import unicodedata
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from unit_id_全局唯一性 import validate_document


class UnitIdGlobalUniquenessTests(unittest.TestCase):
    def setUp(self):
        fixture_path = SPIKE_DIR / "fixtures" / "unit-id-全局唯一性-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            self.valid_document = json.load(fixture_file)

    def assert_single_duplicate_diagnostic(
        self, document, path, duplicate_id, first_path
    ):
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "duplicate_unit_id",
                "path": path,
                "message": (
                    f"unit ID '{duplicate_id}' 重复，首次定义位于 {first_path}。"
                ),
            }
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_valid_document_returns_no_diagnostics_without_mutation(self):
        document = copy.deepcopy(self.valid_document)
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_null_ids_do_not_produce_duplicate_diagnostics(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "unit-id-全局唯一性-boundary-null.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)

        self.assertIsNone(document["ideas"][0]["id"])
        self.assertIsNone(document["tasks"][0]["id"])
        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_empty_ids_do_not_produce_duplicate_diagnostics(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "unit-id-全局唯一性-boundary-empty.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)

        self.assertEqual("", document["ideas"][0]["id"])
        self.assertEqual("", document["tasks"][0]["id"])
        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_unicode_ids_use_exact_equality_without_normalization(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "unit-id-全局唯一性-boundary-unicode.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        composed_id = document["ideas"][0]["id"]
        decomposed_id = document["architecture"][0]["id"]

        self.assertEqual("unit.é.雪", composed_id)
        self.assertEqual("unit.é.雪", decomposed_id)
        self.assertNotEqual(composed_id, decomposed_id)
        self.assertEqual(
            unicodedata.normalize("NFC", composed_id),
            unicodedata.normalize("NFC", decomposed_id),
        )
        self.assertEqual("流程.雪.🧪", document["flows"][0]["id"])
        self.assertEqual(document["flows"][0]["id"], document["tasks"][0]["id"])
        self.assert_single_duplicate_diagnostic(
            document,
            "/tasks/0/id",
            "流程.雪.🧪",
            "/flows/0/id",
        )

    def test_duplicate_id_within_one_collection_is_diagnosed_at_later_record(self):
        document = copy.deepcopy(self.valid_document)
        document["tasks"].append(copy.deepcopy(document["tasks"][0]))

        self.assert_single_duplicate_diagnostic(
            document,
            "/tasks/1/id",
            "task.synthetic.unique",
            "/tasks/0/id",
        )

    def test_duplicate_id_across_collections_is_diagnosed_at_task_id(self):
        document = copy.deepcopy(self.valid_document)
        document["tasks"][0]["id"] = document["flows"][0]["id"]

        self.assert_single_duplicate_diagnostic(
            document,
            "/tasks/0/id",
            "flow.synthetic.unique",
            "/flows/0/id",
        )

    def test_duplicate_diagnostics_are_sorted_by_path(self):
        document = copy.deepcopy(self.valid_document)
        for collection_name in ("ideas", "architecture", "flows", "tasks"):
            document[collection_name].append(
                copy.deepcopy(document[collection_name][0])
            )
        reverse_document = dict(reversed(list(copy.deepcopy(document).items())))
        original = copy.deepcopy(document)
        reverse_original = copy.deepcopy(reverse_document)
        expected = [
            {
                "code": "duplicate_unit_id",
                "path": "/architecture/1/id",
                "message": (
                    "unit ID 'architecture.synthetic.unique' 重复，"
                    "首次定义位于 /architecture/0/id。"
                ),
            },
            {
                "code": "duplicate_unit_id",
                "path": "/flows/1/id",
                "message": (
                    "unit ID 'flow.synthetic.unique' 重复，"
                    "首次定义位于 /flows/0/id。"
                ),
            },
            {
                "code": "duplicate_unit_id",
                "path": "/ideas/1/id",
                "message": (
                    "unit ID 'idea.synthetic.unique' 重复，"
                    "首次定义位于 /ideas/0/id。"
                ),
            },
            {
                "code": "duplicate_unit_id",
                "path": "/tasks/1/id",
                "message": (
                    "unit ID 'task.synthetic.unique' 重复，"
                    "首次定义位于 /tasks/0/id。"
                ),
            },
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(expected, validate_document(reverse_document))
        self.assertEqual(original, document)
        self.assertEqual(reverse_original, reverse_document)


if __name__ == "__main__":
    unittest.main()
