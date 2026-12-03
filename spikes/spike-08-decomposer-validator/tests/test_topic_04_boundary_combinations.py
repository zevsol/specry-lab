import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_04_cross_field import validate_document


class Topic04BoundaryCombinationTests(unittest.TestCase):
    def load_valid_document(self):
        fixture_path = SPIKE_DIR / "fixtures" / "topic-04-cross-field-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            return json.load(fixture_file)

    def test_zero_one_and_many_reference_lengths_are_deterministic(self):
        for length in (0, 1, 257):
            with self.subTest(length=length):
                document = self.load_valid_document()
                document["ideas"] = [
                    {
                        "id": f"idea.synthetic.boundary-{index:03d}",
                        "statement": "Synthetic reference-length boundary probe.",
                    }
                    for index in range(length)
                ]
                document["architecture"][0]["ideaRefs"] = [
                    idea["id"] for idea in document["ideas"]
                ]
                original = copy.deepcopy(document)
                reversed_document = dict(reversed(list(document.items())))

                self.assertEqual([], validate_document(document))
                self.assertEqual([], validate_document(reversed_document))
                self.assertEqual(original, document)
                self.assertEqual(original, reversed_document)
                self.assertEqual(
                    length, len(document["architecture"][0]["ideaRefs"])
                )

    def test_deep_id_long_array_and_aggregated_errors_keep_stable_order(self):
        depth = sys.getrecursionlimit() + 25
        deep_payload = {"leaf": "synthetic"}
        for _ in range(depth):
            deep_payload = {"nested": deep_payload}

        document = self.load_valid_document()
        document["ideas"][0]["id"] = deep_payload
        document["flows"][0]["architectureRefs"] = [None] * 257
        document["tasks"][1]["dependsOn"] = [
            "task.synthetic.missing-prerequisite"
        ]

        expected = [
            {
                "code": "dangling_reference",
                "path": "/architecture/0/ideaRefs/0",
                "message": (
                    "架构记录 'architecture.synthetic.refs' 的来源想法 "
                    "'idea.synthetic.refs' 不存在。"
                ),
            }
        ]
        expected.extend(
            {
                "code": "invalid_reference",
                "path": f"/flows/0/architectureRefs/{index}",
                "message": (
                    "流程 'flow.synthetic.refs' 的架构引用"
                    "必须是非空字符串 ID。"
                ),
            }
            for index in sorted(range(257), key=str)
        )
        expected.append(
            {
                "code": "dangling_reference",
                "path": "/tasks/1/dependsOn/0",
                "message": (
                    "任务 'task.synthetic.refs-follow-up' 的依赖 "
                    "'task.synthetic.missing-prerequisite' 不存在。"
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
        self.assertEqual(
            [None] * 257, document["flows"][0]["architectureRefs"]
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
