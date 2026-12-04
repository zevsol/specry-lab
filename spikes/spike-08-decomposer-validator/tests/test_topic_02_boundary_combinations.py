import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_02_cross_field import validate_document


class Topic02BoundaryCombinationTests(unittest.TestCase):
    def load_valid_document(self):
        fixture_path = SPIKE_DIR / "fixtures" / "topic-02-cross-field-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            return json.load(fixture_file)

    def test_zero_one_and_many_assertion_lengths_are_deterministic(self):
        for length in (0, 1, 257):
            with self.subTest(length=length):
                document = self.load_valid_document()
                document["tasks"][0]["assertions"] = [
                    {
                        "description": f"Run synthetic assertion {index:03d}.",
                        "expected": f"Synthetic assertion {index:03d} passes.",
                    }
                    for index in range(length)
                ]
                reversed_document = dict(reversed(list(document.items())))

                self.assertEqual([], validate_document(document))
                self.assertEqual([], validate_document(reversed_document))
                self.assertEqual(length, len(document["tasks"][0]["assertions"]))

    def test_deep_nested_value_long_array_and_aggregated_errors_keep_stable_order(self):
        depth = sys.getrecursionlimit() + 25
        deep_payload = {"leaf": "synthetic"}
        for _ in range(depth):
            deep_payload = {"nested": deep_payload}

        document = self.load_valid_document()
        document["architecture"][0]["ideaRefs"] = [
            "idea.synthetic.missing-source"
        ]
        del document["architecture"][0]["kind"]
        document["tasks"][0]["assertions"] = [None] * 257
        document["tasks"][1]["dependsOn"] = [
            "task.synthetic.missing-prerequisite"
        ]
        document["tasks"][1]["assertions"] = [
            {
                "description": "Run a synthetic deep-value check.",
                "expected": deep_payload,
            }
        ]

        expected = [
            {
                "code": "dangling_reference",
                "path": "/architecture/0/ideaRefs/0",
                "message": (
                    "架构记录 'architecture.synthetic.nested' 的来源想法 "
                    "'idea.synthetic.missing-source' 不存在。"
                ),
            },
            {
                "code": "missing_required_field",
                "path": "/architecture/0/kind",
                "message": (
                    "架构记录 'architecture.synthetic.nested' "
                    "缺少必填字段 'kind'。"
                ),
            },
        ]
        expected.extend(
            {
                "code": "invalid_assertion",
                "path": f"/tasks/0/assertions/{index}",
                "message": (
                    "任务 'task.synthetic.nested' 的验收断言 "
                    f"/tasks/0/assertions/{index} 必须是对象。"
                ),
            }
            for index in sorted(range(257), key=str)
        )
        expected.extend(
            [
                {
                    "code": "invalid_text",
                    "path": "/tasks/1/assertions/0/expected",
                    "message": (
                        "任务 'task.synthetic.nested-follow-up' 的验收断言 "
                        "/tasks/1/assertions/0 的 'expected' 必须是非空字符串。"
                    ),
                },
                {
                    "code": "dangling_reference",
                    "path": "/tasks/1/dependsOn/0",
                    "message": (
                        "任务 'task.synthetic.nested-follow-up' 的依赖 "
                        "'task.synthetic.missing-prerequisite' 不存在。"
                    ),
                },
            ]
        )

        diagnostics = validate_document(document)

        self.assertEqual(261, len(diagnostics))
        self.assertEqual(expected, diagnostics)
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(
            expected,
            validate_document(dict(reversed(list(document.items())))),
        )
        self.assertEqual([None] * 257, document["tasks"][0]["assertions"])

        current = document["tasks"][1]["assertions"][0]["expected"]
        for _ in range(depth):
            current = current["nested"]
        self.assertEqual({"leaf": "synthetic"}, current)


if __name__ == "__main__":
    unittest.main()
