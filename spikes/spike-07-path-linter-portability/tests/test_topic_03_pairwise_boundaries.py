import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_pairwise_boundaries import compare_path_pair

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "topic-03-pairwise-boundaries.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    PAIRS = json.load(fixture_file)["pairs"]


class Topic03PairwiseBoundaryTests(unittest.TestCase):
    def test_every_unc_pair_has_an_explicit_equivalent_or_reject_result(self):
        for pair in PAIRS:
            with self.subTest(pair_id=pair["id"]):
                expected = pair["expected"]
                actual = compare_path_pair(pair["left"], pair["right"])
                self.assertEqual(expected, actual)
                self.assertEqual(expected, compare_path_pair(pair["left"], pair["right"]))

                if expected["decision"] == "equivalent":
                    self.assertEqual("canonical_match", actual["reason"])
                    self.assertEqual(
                        actual["left_canonical"], actual["right_canonical"]
                    )
                    self.assertIsNone(actual["diagnostic"])
                    self.assertEqual(
                        expected, compare_path_pair(pair["right"], pair["left"])
                    )
                else:
                    self.assertEqual("reject", actual["decision"])
                    if actual["reason"] == "canonical_mismatch":
                        self.assertNotEqual(
                            actual["left_canonical"], actual["right_canonical"]
                        )
                        self.assertIsNone(actual["diagnostic"])
                    else:
                        self.assertIsNone(actual["left_canonical"])
                        self.assertIsNone(actual["right_canonical"])
                        diagnostic = actual["diagnostic"]
                        self.assertIn(diagnostic["member"], ("left", "right"))
                        self.assertGreaterEqual(diagnostic["offset"], 0)
                        self.assertTrue(
                            diagnostic["message"].startswith(
                                f"{diagnostic['member']}[{diagnostic['offset']}]: "
                            )
                        )

    def test_each_unc_boundary_has_equivalent_and_rejected_pairs(self):
        self.assertEqual(8, len(PAIRS))
        self.assertEqual(8, len({pair["id"] for pair in PAIRS}))
        for pair in PAIRS:
            with self.subTest(pair_id=pair["id"]):
                self.assertTrue(pair["left"].startswith(("\\\\", "//")))
                self.assertTrue(pair["right"].startswith(("\\\\", "//")))
                self.assertTrue(
                    pair["left"].replace("\\", "/").startswith("//server/share/")
                )
                self.assertTrue(
                    pair["right"].replace("\\", "/").startswith("//server/share/")
                )
        for boundary in (
            "percent-encoding",
            "unicode-normalization",
            "mixed-separator",
        ):
            with self.subTest(boundary=boundary):
                decisions = {
                    pair["expected"]["decision"]
                    for pair in PAIRS
                    if pair["boundary"] == boundary
                }
                self.assertEqual({"equivalent", "reject"}, decisions)


if __name__ == "__main__":
    unittest.main()
