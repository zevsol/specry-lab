import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_03_cross_field import validate_document


class Topic03BoundaryCombinationTests(unittest.TestCase):
    def load_valid_document(self):
        fixture_path = SPIKE_DIR / "fixtures" / "topic-03-cross-field-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            return json.load(fixture_file)

    def make_task(self, unit_id):
        return {
            "id": unit_id,
            "flowRefs": ["flow.synthetic.unique"],
            "description": "Synthetic boundary task.",
            "assertions": [
                {
                    "description": "Run a synthetic boundary check.",
                    "expected": "The synthetic boundary check passes.",
                }
            ],
        }

    def test_zero_one_and_many_task_lengths_are_deterministic(self):
        for length in (0, 1, 257):
            with self.subTest(length=length):
                document = self.load_valid_document()
                document["tasks"] = [
                    self.make_task(f"task.synthetic.boundary-{index:03d}")
                    for index in range(length)
                ]
                original = copy.deepcopy(document)
                reversed_document = dict(reversed(list(document.items())))

                self.assertEqual([], validate_document(document))
                self.assertEqual([], validate_document(reversed_document))
                self.assertEqual(original, document)
                self.assertEqual(original, reversed_document)
                self.assertEqual(length, len(document["tasks"]))

    def test_deep_id_long_array_and_aggregated_errors_keep_stable_order(self):
        depth = sys.getrecursionlimit() + 25
        deep_payload = {"leaf": "synthetic"}
        for _ in range(depth):
            deep_payload = {"nested": deep_payload}

        document = self.load_valid_document()
        document["ideas"][0]["id"] = deep_payload
        document["tasks"] = [
            self.make_task("flow.synthetic.unique") for _ in range(257)
        ]
        document["tasks"][1]["dependsOn"] = [
            "task.synthetic.missing-prerequisite"
        ]

        expected = [
            {
                "code": "dangling_reference",
                "path": "/architecture/0/ideaRefs/0",
                "message": (
                    "架构记录 'architecture.synthetic.unique' 的来源想法 "
                    "'idea.synthetic.unique' 不存在。"
                ),
            }
        ]
        for index in sorted(range(257), key=str):
            if index == 1:
                expected.append(
                    {
                        "code": "dangling_reference",
                        "path": "/tasks/1/dependsOn/0",
                        "message": (
                            "任务 'flow.synthetic.unique' 的依赖 "
                            "'task.synthetic.missing-prerequisite' 不存在。"
                        ),
                    }
                )
            expected.append(
                {
                    "code": "duplicate_unit_id",
                    "path": f"/tasks/{index}/id",
                    "message": (
                        "unit ID 'flow.synthetic.unique' 重复，"
                        "首次定义位于 /flows/0/id。"
                    ),
                }
            )

        diagnostics = validate_document(document)

        self.assertEqual(259, len(diagnostics))
        self.assertEqual(expected, diagnostics)
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(
            expected,
            validate_document(dict(reversed(list(document.items())))),
        )
        self.assertEqual(257, len(document["tasks"]))
        self.assertTrue(
            all(task["id"] == "flow.synthetic.unique" for task in document["tasks"])
        )
        self.assertEqual(
            ["task.synthetic.missing-prerequisite"],
            document["tasks"][1]["dependsOn"],
        )

        current = document["ideas"][0]["id"]
        for _ in range(depth):
            current = current["nested"]
        self.assertEqual({"leaf": "synthetic"}, current)


if __name__ == "__main__":
    unittest.main()
