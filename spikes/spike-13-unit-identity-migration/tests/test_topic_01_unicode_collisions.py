import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import unicodedata
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SPIKE_DIR.parents[1]
SCRIPT_PATH = SPIKE_DIR / "src" / "topic_01_unicode_collisions.py"
FIXTURE_PATH = (
    SPIKE_DIR / "fixtures" / "mutations" / "topic-01-unicode-collisions.json"
)
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_unicode_collisions import (
    evaluate_unicode_collisions,
    render_results,
)


class Topic01UnicodeCollisionSafetyTest(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

    def results(self, profile, fixture=None):
        return evaluate_unicode_collisions(
            self.fixture if fixture is None else fixture,
            profile,
        )

    def result(self, case_id, profile="synthetic-linux-mixed"):
        return next(
            result
            for result in self.results(profile)
            if result["case_id"] == case_id
        )

    def test_all_platform_input_profiles_match_the_explicit_collision_contract(self):
        profile_results = {}
        for profile in self.fixture["profiles"]:
            with self.subTest(profile=profile):
                results = self.results(profile)
                profile_results[profile] = results
                self.assertEqual(
                    [case["case_id"] for case in self.fixture["cases"]],
                    [result["case_id"] for result in results],
                )
                for case, result in zip(self.fixture["cases"], results):
                    with self.subTest(profile=profile, case_id=case["case_id"]):
                        expected = case["expected"]
                        observed = {key: result[key] for key in expected}
                        self.assertEqual(expected, observed)

        baseline = profile_results["synthetic-linux-mixed"]
        for profile, results in profile_results.items():
            with self.subTest(profile=profile):
                self.assertEqual(baseline, results)

    def test_nfc_nfd_casefold_and_compatibility_form_one_visible_collision(self):
        units = {
            unit["id"]: unit["display_name"]
            for unit in self.fixture["cases"][0]["units"]
        }
        nfc = units["nfc-owner"]
        nfd = units["nfd-owner"]

        self.assertEqual("Café", nfc)
        self.assertEqual("Cafe\u0301", nfd)
        self.assertNotEqual(nfc, nfd)
        self.assertEqual(nfc, unicodedata.normalize("NFC", nfd))
        self.assertEqual(nfd, unicodedata.normalize("NFD", nfc))

        result = self.result("canonical-and-casefold-collision")
        owners = ["nfc-owner", "nfd-owner", "upper-owner"]
        self.assertEqual(
            [{"normalized_alias": "café", "unit_ids": owners}],
            result["collisions"],
        )
        for query, targets in result["queries"].items():
            with self.subTest(query=query):
                self.assertEqual(owners, targets)

    def test_casefold_expansion_and_fullwidth_input_collide_without_hiding_targets(self):
        result = self.result("compatibility-and-casefold-expansion-collision")
        owners = ["fullwidth-owner", "sharp-s-owner", "upper-expanded-owner"]

        self.assertEqual(
            [{"normalized_alias": "strasse", "unit_ids": owners}],
            result["collisions"],
        )
        for query, targets in result["queries"].items():
            with self.subTest(query=query):
                self.assertEqual(owners, targets)

    def test_same_owner_unicode_variants_are_idempotent_not_a_cross_unit_collision(self):
        result = self.result("same-owner-variants-are-idempotent")

        self.assertEqual({"single-owner": 1}, result["alias_counts"])
        self.assertEqual([], result["collisions"])
        for query, targets in result["queries"].items():
            with self.subTest(query=query):
                self.assertEqual(["single-owner"], targets)

    def test_casefold_does_not_strip_accents_or_merge_distinct_names(self):
        result = self.result("accents-remain-significant")

        self.assertEqual([], result["collisions"])
        self.assertEqual(["accented-owner"], result["queries"]["CAFE\u0301"])
        self.assertEqual(["accented-owner"], result["queries"]["CAFÉ"])
        self.assertEqual(["ascii-owner"], result["queries"]["Cafe"])
        self.assertEqual(["ascii-owner"], result["queries"]["CAFE"])

    def test_unit_order_does_not_change_results_or_mutate_the_fixture(self):
        original = copy.deepcopy(self.fixture)
        reordered = copy.deepcopy(self.fixture)
        for case in reordered["cases"]:
            case["units"].reverse()

        for profile in self.fixture["profiles"]:
            with self.subTest(profile=profile):
                self.assertEqual(
                    self.results(profile),
                    self.results(profile, reordered),
                )
        self.assertEqual(original, self.fixture)

    def test_independent_commands_replay_byte_identical_results_across_hash_seeds(self):
        outputs = []
        for hash_seed in ("1", "98765"):
            environment = os.environ.copy()
            environment["PYTHONHASHSEED"] = hash_seed
            environment["PYTHONDONTWRITEBYTECODE"] = "1"
            result = subprocess.run(
                [sys.executable, str(SCRIPT_PATH)],
                cwd=REPO_ROOT,
                env=environment,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, result.returncode, result.stderr.decode("utf-8"))
            self.assertEqual(b"", result.stderr)
            outputs.append(result.stdout)

        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(render_results(self.fixture).encode("utf-8"), outputs[0])
        self.assertTrue(outputs[0].endswith(b"\n"))
        self.assertFalse(outputs[0].endswith(b"\n\n"))


if __name__ == "__main__":
    unittest.main()
