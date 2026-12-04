import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_05_diagnostic_outputs import render_json_report, render_sarif_report

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "topic-05-diagnostic-outputs.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]


class Topic05DiagnosticOutputTests(unittest.TestCase):
    def test_json_and_sarif_preserve_rule_codes_and_locations(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                json_document = json.loads(render_json_report(case["path"]))
                sarif_document = json.loads(render_sarif_report(case["path"]))
                run = sarif_document["runs"][0]

                json_diagnostics = [
                    (item["code"], item["path"], item["offset"])
                    for item in json_document["diagnostics"]
                ]
                sarif_diagnostics = []
                for result in run["results"]:
                    physical_location = result["locations"][0]["physicalLocation"]
                    sarif_diagnostics.append(
                        (
                            result["ruleId"],
                            physical_location["artifactLocation"]["uri"],
                            physical_location["region"]["charOffset"],
                        )
                    )

                expected = [
                    (item["code"], item["path"], item["offset"])
                    for item in case["expected_diagnostics"]
                ]
                self.assertEqual(expected, json_diagnostics)
                self.assertEqual(json_diagnostics, sarif_diagnostics)
                self.assertEqual(
                    [item["message"] for item in json_document["diagnostics"]],
                    [result["message"]["text"] for result in run["results"]],
                )
                self.assertEqual(
                    sorted({item[0] for item in json_diagnostics}),
                    [rule["id"] for rule in run["tool"]["driver"]["rules"]],
                )

    def test_path_analysis_and_decoding_match_in_both_formats(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                json_text = render_json_report(case["path"])
                sarif_text = render_sarif_report(case["path"])
                json_document = json.loads(json_text)
                sarif_document = json.loads(sarif_text)
                run = sarif_document["runs"][0]

                self.assertEqual("2.1.0", sarif_document["version"])
                self.assertEqual(
                    "url-percent-escape-lexical", json_document["path_syntax"]
                )
                self.assertEqual(
                    json_document["path_syntax"], run["properties"]["pathSyntax"]
                )
                self.assertEqual(case["path"], json_document["input_path"])
                self.assertEqual(case["path"], run["properties"]["inputPath"])
                self.assertEqual(
                    case["expected_decoded"], json_document["decoded_path"]
                )
                self.assertEqual(
                    json_document["decoded_path"], run["properties"]["decodedPath"]
                )
                self.assertEqual(json_text, render_json_report(case["path"]))
                self.assertEqual(sarif_text, render_sarif_report(case["path"]))


if __name__ == "__main__":
    unittest.main()
