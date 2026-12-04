import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_cross_field import validate_document


class Topic01BoundaryCombinationTests(unittest.TestCase):
    def load_valid_document(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "root-object-与-additional-properties-valid.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            return json.load(fixture_file)

    def test_zero_one_and_many_valid_array_lengths_are_deterministic(self):
        for length in (0, 1, 257):
            with self.subTest(length=length):
                document = self.load_valid_document()
                document["ideas"] = [
                    {
                        "id": f"idea.synthetic.boundary-{index:03d}",
                        "statement": "Synthetic array-length boundary probe.",
                    }
                    for index in range(length)
                ]
                reversed_document = dict(reversed(list(document.items())))

                self.assertEqual([], validate_document(document))
                self.assertEqual([], validate_document(reversed_document))

    def test_deep_payload_long_array_and_aggregated_errors_keep_stable_order(self):
        depth = sys.getrecursionlimit() + 25
        deep_payload = {"leaf": "synthetic"}
        for _ in range(depth):
            deep_payload = {"nested": deep_payload}

        document = {
            "ideas": [None] * 257,
            "architecture": [
                {
                    "id": "decision.synthetic.invalid",
                    "ideaRefs": ["idea.synthetic.missing"],
                    "kind": "decision",
                    "status": "pending",
                    "statement": "",
                }
            ],
            "flows": [],
            "tasks": [],
            "zeta": {"synthetic": True},
            "alpha": deep_payload,
        }
        expected = [
            {
                "code": "unknown_root_property",
                "path": "/alpha",
                "message": "根对象不允许额外属性 alpha。",
            },
            {
                "code": "unknown_root_property",
                "path": "/zeta",
                "message": "根对象不允许额外属性 zeta。",
            },
        ]
        expected.extend(
            {
                "code": "invalid_record",
                "path": f"/ideas/{index}",
                "message": f"想法 /ideas/{index} 必须是对象。",
            }
            for index in range(257)
        )
        expected.extend(
            [
                {
                    "code": "invalid_text",
                    "path": "/architecture/0/statement",
                    "message": (
                        "架构记录 'decision.synthetic.invalid' 的 'statement' "
                        "必须是非空字符串。"
                    ),
                },
                {
                    "code": "dangling_reference",
                    "path": "/architecture/0/ideaRefs/0",
                    "message": (
                        "架构记录 'decision.synthetic.invalid' 的来源想法 "
                        "'idea.synthetic.missing' 不存在。"
                    ),
                },
                {
                    "code": "decision_must_be_confirmed",
                    "path": "/architecture/0/status",
                    "message": (
                        "决定 'decision.synthetic.invalid' 必须标为 'confirmed'，"
                        "不得保持 'pending'。"
                    ),
                },
            ]
        )

        diagnostics = validate_document(document)

        self.assertEqual(262, len(diagnostics))
        self.assertEqual(expected, diagnostics)
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(
            expected,
            validate_document(dict(reversed(list(document.items())))),
        )
        self.assertEqual([None] * 257, document["ideas"])

        current = document["alpha"]
        for _ in range(depth):
            current = current["nested"]
        self.assertEqual({"leaf": "synthetic"}, current)


if __name__ == "__main__":
    unittest.main()
