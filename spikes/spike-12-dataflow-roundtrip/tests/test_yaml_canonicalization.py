import json
import sys
import unittest
from pathlib import Path

import yaml

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from yaml_canonicalization import CanonicalizationError, Diagnostic, canonicalize


class YamlCanonicalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        valid_path = SPIKE_DIR / "fixtures" / "yaml-canonicalization-valid.json"
        invalid_path = SPIKE_DIR / "fixtures" / "yaml-canonicalization-invalid.json"
        boundary_path = SPIKE_DIR / "fixtures" / "yaml-canonicalization-boundary.json"
        cls.valid_fixture = json.loads(valid_path.read_text(encoding="utf-8"))
        cls.invalid_fixture = json.loads(invalid_path.read_text(encoding="utf-8"))
        boundary_fixture = json.loads(boundary_path.read_text(encoding="utf-8"))
        cls.boundary_cases = {
            case["name"]: case for case in boundary_fixture["cases"]
        }

    def test_valid_fixture_contract(self):
        source = self.valid_fixture["source"]
        equivalent_source = self.valid_fixture["equivalent_source"]
        expected = self.valid_fixture["expected"]
        expected_data = self.valid_fixture["expected_data"]

        actual = canonicalize(source)
        equivalent_actual = canonicalize(equivalent_source)

        self.assertEqual(actual, expected)
        self.assertEqual(equivalent_actual, expected)

        self.assertEqual(yaml.safe_load(source), expected_data)
        self.assertEqual(yaml.safe_load(equivalent_source), expected_data)
        self.assertEqual(yaml.safe_load(expected), expected_data)
        self.assertEqual(yaml.safe_load(actual), expected_data)
        self.assertEqual(yaml.safe_load(equivalent_actual), expected_data)

        self.assertEqual(canonicalize(actual), actual)
        self.assertEqual(canonicalize(expected), expected)
        self.assertEqual(canonicalize(canonicalize(source)), canonicalize(source))

    def test_empty_value_is_emitted_as_explicit_null(self):
        case = self.boundary_cases["empty-value"]

        actual = canonicalize(case["source"])

        self.assertEqual(case["source"], "empty:\n")
        self.assertEqual(actual, "empty: null\n")
        self.assertEqual(actual, case["expected"])
        self.assertEqual(yaml.safe_load(case["source"]), {"empty": None})
        self.assertEqual(yaml.safe_load(actual), case["expected_data"])
        self.assertEqual(canonicalize(actual), actual)

    def test_unicode_combining_and_non_bmp_scalars_are_preserved(self):
        case = self.boundary_cases["unicode-codepoint-preservation"]

        actual = canonicalize(case["source"])
        actual_data = yaml.safe_load(actual)

        self.assertEqual(actual, "a: e\u0301\nz: 😀\n")
        self.assertEqual(actual, case["expected"])
        self.assertEqual(actual_data, case["expected_data"])
        self.assertEqual([ord(char) for char in actual_data["a"]], [0x65, 0x301])
        self.assertEqual([ord(char) for char in actual_data["z"]], [0x1F600])
        self.assertNotEqual(actual_data["a"], "\u00e9")
        self.assertEqual(canonicalize(actual), actual)

    def test_invalid_fixture_has_exact_located_diagnostic(self):
        source = self.invalid_fixture["source"]
        expected = self.invalid_fixture["expected_rejection"]["diagnostic"]

        with self.assertRaises(CanonicalizationError) as raised:
            canonicalize(source)
        with self.assertRaises(CanonicalizationError) as repeated:
            canonicalize(source)

        self.assertEqual(len(raised.exception.diagnostics), 1)
        diagnostic = raised.exception.diagnostics[0]
        self.assertEqual(diagnostic.code, "invalid-yaml")
        self.assertEqual(diagnostic.code, expected["code"])
        self.assertEqual(diagnostic.path, expected["path"])
        self.assertEqual(diagnostic.message, expected["message"])
        self.assertEqual((diagnostic.line, diagnostic.column), (2, 1))
        self.assertEqual(
            (diagnostic.line, diagnostic.column),
            (expected["line"], expected["column"]),
        )
        self.assertEqual(str(diagnostic), expected["formatted"])
        self.assertEqual(str(raised.exception), expected["formatted"])
        self.assertEqual(raised.exception.diagnostics, repeated.exception.diagnostics)
        self.assertEqual(str(raised.exception), str(repeated.exception))

    def test_diagnostics_have_stable_location_order(self):
        early = Diagnostic("invalid-yaml", "$", "early", line=1, column=2)
        path_a = Diagnostic(
            "invalid-yaml", "$.a", "same location", line=1, column=5
        )
        path_b = Diagnostic(
            "invalid-yaml", "$.b", "same location", line=1, column=5
        )
        late = Diagnostic("invalid-yaml", "$", "late", line=3, column=1)
        unknown = Diagnostic("invalid-yaml", "$", "unknown location")
        diagnostics = (unknown, late, path_b, path_a, early)
        expected = (early, path_a, path_b, late, unknown)

        for candidate in (diagnostics, tuple(reversed(diagnostics))):
            with self.subTest(order=[diagnostic.path for diagnostic in candidate]):
                error = CanonicalizationError(candidate)
                self.assertEqual(error.diagnostics, expected)
                self.assertEqual(
                    str(error),
                    "\n".join(str(diagnostic) for diagnostic in expected),
                )


if __name__ == "__main__":
    unittest.main()
