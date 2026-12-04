import json
import sys
import unittest
from pathlib import Path

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from json_canonicalization import CanonicalizationError, Diagnostic, canonicalize


def _reject_duplicate_keys(pairs):
    document = {}
    for key, value in pairs:
        if key in document:
            raise ValueError(f"duplicate object key: {key}")
        document[key] = value
    return document


def _load_json(source):
    return json.loads(source, object_pairs_hook=_reject_duplicate_keys)


class JsonCanonicalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "json-canonicalization-valid.json"
        invalid_path = SPIKE_DIR / "fixtures" / "json-canonicalization-invalid.json"
        boundary_path = SPIKE_DIR / "fixtures" / "json-canonicalization-boundary.json"
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        cls.invalid_fixture = json.loads(invalid_path.read_text(encoding="utf-8"))
        boundary_fixture = json.loads(boundary_path.read_text(encoding="utf-8"))
        cls.boundary_cases = {
            case["name"]: case for case in boundary_fixture["cases"]
        }

    def test_valid_fixture_contract(self):
        source = self.fixture["source"]
        equivalent_source = self.fixture["equivalent_source"]
        expected = self.fixture["expected"]
        expected_data = self.fixture["expected_data"]

        actual = canonicalize(source)
        equivalent_actual = canonicalize(equivalent_source)

        self.assertEqual(actual, expected)
        self.assertEqual(equivalent_actual, expected)
        self.assertNotIn("\r", actual)
        self.assertIn("雪", actual)
        self.assertNotIn("\\u96ea", actual)
        self.assertIn('"z":[2,1]', actual)

        self.assertEqual(_load_json(source), expected_data)
        self.assertEqual(_load_json(equivalent_source), expected_data)
        self.assertEqual(_load_json(expected), expected_data)
        self.assertEqual(_load_json(actual), expected_data)
        self.assertEqual(_load_json(equivalent_actual), expected_data)

        self.assertEqual(canonicalize(source), actual)
        self.assertEqual(canonicalize(actual), actual)
        self.assertEqual(canonicalize(expected), expected)
        self.assertEqual(canonicalize(canonicalize(source)), canonicalize(source))

    def test_null_value_is_preserved(self):
        case = self.boundary_cases["null-value"]

        actual = canonicalize(case["source"])

        self.assertEqual(case["source"], '{"empty":null}\n')
        self.assertEqual(actual, '{"empty":null}\n')
        self.assertEqual(actual, case["expected"])
        self.assertEqual(_load_json(case["source"]), {"empty": None})
        self.assertEqual(_load_json(actual), case["expected_data"])
        self.assertIsNone(_load_json(actual)["empty"])
        self.assertEqual(canonicalize(actual), actual)

    def test_unicode_combining_and_non_bmp_scalars_are_preserved(self):
        case = self.boundary_cases["unicode-codepoint-preservation"]

        actual = canonicalize(case["source"])
        actual_data = _load_json(actual)

        self.assertEqual(actual, '{"a":"e\u0301","z":"😀"}\n')
        self.assertEqual(actual, case["expected"])
        self.assertEqual(actual_data, case["expected_data"])
        self.assertEqual([ord(char) for char in actual_data["a"]], [0x65, 0x301])
        self.assertEqual([ord(char) for char in actual_data["z"]], [0x1F600])
        self.assertNotEqual(actual_data["a"], "\u00e9")
        self.assertNotIn("\\u0301", actual)
        self.assertNotIn("\\ud83d", actual)
        self.assertEqual(canonicalize(actual), actual)

    def test_invalid_fixture_has_exact_located_diagnostic(self):
        source = self.invalid_fixture["source"]
        expected = self.invalid_fixture["expected_rejection"]["diagnostic"]

        self.assertEqual(json.loads(source), {"a": 2})
        with self.assertRaises(CanonicalizationError) as raised:
            canonicalize(source)
        with self.assertRaises(CanonicalizationError) as repeated:
            canonicalize(source)

        self.assertEqual(len(raised.exception.diagnostics), 1)
        diagnostic = raised.exception.diagnostics[0]
        self.assertEqual(diagnostic.code, "duplicate-key")
        self.assertEqual(diagnostic.code, expected["code"])
        self.assertEqual(diagnostic.path, expected["path"])
        self.assertEqual(diagnostic.message, expected["message"])
        self.assertEqual((diagnostic.line, diagnostic.column), (1, 10))
        self.assertEqual(
            (diagnostic.line, diagnostic.column),
            (expected["line"], expected["column"]),
        )
        self.assertEqual(str(diagnostic), expected["formatted"])
        self.assertEqual(str(raised.exception), expected["formatted"])
        self.assertEqual(raised.exception.diagnostics, repeated.exception.diagnostics)
        self.assertEqual(str(raised.exception), str(repeated.exception))

    def test_invalid_json_syntax_has_exact_located_diagnostic(self):
        with self.assertRaises(CanonicalizationError) as raised:
            canonicalize('{"a": }')

        self.assertEqual(
            raised.exception.diagnostics,
            (
                Diagnostic(
                    code="invalid-json",
                    path="$",
                    message="invalid JSON syntax",
                    line=1,
                    column=7,
                ),
            ),
        )
        self.assertEqual(
            str(raised.exception),
            "<input>:1:7: $: invalid-json: invalid JSON syntax",
        )

    def test_diagnostics_have_stable_location_order(self):
        early = Diagnostic("invalid-json", "$", "early", line=1, column=2)
        path_a = Diagnostic(
            "duplicate-key", '$["a"]', "same location", line=1, column=5
        )
        path_b = Diagnostic(
            "duplicate-key", '$["b"]', "same location", line=1, column=5
        )
        late = Diagnostic("duplicate-key", "$", "late", line=3, column=1)
        unknown = Diagnostic("invalid-json", "$", "unknown location")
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
