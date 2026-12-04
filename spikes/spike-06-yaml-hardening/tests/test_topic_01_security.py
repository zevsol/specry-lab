import importlib
import sys
import unittest
from pathlib import Path
from unittest import mock


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

load_document = importlib.import_module(
    "重复_mapping_key_的拒绝与定位"
).load_document
from topic_01_projection_references import (
    ALIAS_DEPTH_LIMIT,
    DIAGNOSTIC_LIMIT,
    load_and_project,
)


INPUT_BYTE_LIMIT = 64 * 1024
ENTRY_POINTS = (load_document, load_and_project)


def diagnostic_tuples(result):
    return [
        (
            diagnostic.code,
            diagnostic.path,
            diagnostic.message,
            diagnostic.source,
            diagnostic.line,
            diagnostic.column,
        )
        for diagnostic in result.diagnostics
    ]


def rejected_document(result):
    return result.document if hasattr(result, "document") else result.projection


class Topic01SecurityRegressionTests(unittest.TestCase):
    def setUp(self):
        self.external_guards = []
        for target in (
            "os.system",
            "subprocess.Popen",
            "subprocess.run",
            "socket.create_connection",
            "socket.socket",
            "builtins.open",
        ):
            patcher = mock.patch(
                target,
                side_effect=AssertionError(f"external operation blocked: {target}"),
            )
            self.external_guards.append(patcher.start())
            self.addCleanup(patcher.stop)

    def tearDown(self):
        for guard in self.external_guards:
            self.assertEqual(0, guard.call_count)

    def assert_stable_rejection(self, entry_point, yaml_text, source):
        first = entry_point(yaml_text, source)
        second = entry_point(yaml_text, source)

        self.assertIs(first.valid, False)
        self.assertIsNone(rejected_document(first))
        self.assertEqual(first, second)
        return first

    def assert_no_input_fragment(self, result, *fragments):
        rendered = repr(diagnostic_tuples(result))
        for fragment in fragments:
            self.assertNotIn(fragment, rendered)

    def test_malicious_and_malformed_yaml_never_executes_or_echoes_payload(self):
        secret = "SPIKE06_DO_NOT_EXECUTE_OR_ECHO_9f27"
        cases = {
            "python-object-tag": (
                "data_nodes: []\n"
                "operations: []\n"
                "payload: !!python/object/apply:os.system "
                f"['{secret}']\n"
            ),
            "unterminated-flow": f"data_nodes: [{secret}\noperations: []\n",
        }

        for case_name, yaml_text in cases.items():
            for entry_point in ENTRY_POINTS:
                with self.subTest(case=case_name, entry=entry_point.__name__):
                    source = f"<topic-01-security-{case_name}>"
                    result = self.assert_stable_rejection(
                        entry_point, yaml_text, source
                    )

                    self.assertEqual(1, len(result.diagnostics))
                    diagnostic = result.diagnostics[0]
                    self.assertEqual("invalid-yaml", diagnostic.code)
                    self.assertEqual("", diagnostic.path)
                    self.assertEqual(
                        "YAML input could not be loaded safely",
                        diagnostic.message,
                    )
                    self.assertEqual(source, diagnostic.source)
                    self.assert_no_input_fragment(
                        result, secret, "!!python/object/apply"
                    )

    def test_oversized_input_has_one_stable_generic_diagnostic(self):
        secret = "SPIKE06_OVERSIZE_DO_NOT_ECHO_51b8"
        yaml_text = (
            "data_nodes: []\noperations: []\npadding: "
            + secret
            + "x" * INPUT_BYTE_LIMIT
            + "\n"
        )
        self.assertGreater(len(yaml_text.encode("utf-8")), INPUT_BYTE_LIMIT)

        for entry_point in ENTRY_POINTS:
            with self.subTest(entry=entry_point.__name__):
                result = self.assert_stable_rejection(
                    entry_point, yaml_text, "<topic-01-security-oversized>"
                )

                self.assertEqual(
                    [
                        (
                            "input-too-large",
                            "",
                            f"input exceeds {INPUT_BYTE_LIMIT}-byte limit",
                            "<topic-01-security-oversized>",
                            1,
                            1,
                        )
                    ],
                    diagnostic_tuples(result),
                )
                self.assert_no_input_fragment(result, secret, "x" * 128)

    def test_overlong_duplicate_key_is_redacted_without_losing_location(self):
        secret = "SPIKE06_DUPLICATE_DO_NOT_ECHO_" + "d" * 80
        yaml_text = f"metadata:\n  {secret}: first\n  {secret}: second\n"
        source = "<topic-01-security-duplicate>"

        for entry_point in ENTRY_POINTS:
            with self.subTest(entry=entry_point.__name__):
                result = self.assert_stable_rejection(
                    entry_point, yaml_text, source
                )

                self.assertEqual(
                    [
                        (
                            "duplicate-mapping-key",
                            "metadata.<redacted>",
                            "duplicate mapping key '<redacted>' at "
                            "metadata.<redacted>; first defined at "
                            f"{source}:2:3",
                            source,
                            3,
                            3,
                        )
                    ],
                    diagnostic_tuples(result),
                )
                self.assert_no_input_fragment(result, secret)

    def test_overdeep_alias_with_overlong_anchor_is_redacted(self):
        secret = "SPIKE06_ALIAS_DO_NOT_ECHO_" + "a" * 80
        anchor_0 = f"{secret}-0"
        anchor_1 = f"{secret}-1"
        anchor_2 = f"{secret}-2"
        yaml_text = (
            "aliases:\n"
            f"  level_0: &{anchor_0} {{value: ok}}\n"
            f"  level_1: &{anchor_1}\n"
            f"    next: *{anchor_0}\n"
            f"  level_2: &{anchor_2}\n"
            f"    next: *{anchor_1}\n"
            f"  use: *{anchor_2}\n"
            "data_nodes: []\n"
            "operations: []\n"
        )

        result = self.assert_stable_rejection(
            load_and_project, yaml_text, "<topic-01-security-alias>"
        )

        self.assertEqual(
            [
                (
                    "alias-depth-exceeded",
                    "",
                    "alias '<redacted>' expands to depth 3; limit is "
                    f"{ALIAS_DEPTH_LIMIT}",
                    "<topic-01-security-alias>",
                    7,
                    8,
                )
            ],
            diagnostic_tuples(result),
        )
        self.assert_no_input_fragment(result, secret)

    def test_excess_references_are_capped_without_echoing_long_ids(self):
        reference_secret = "SPIKE06_REFERENCE_DO_NOT_ECHO_" + "r" * 80
        operation_secret = "SPIKE06_OPERATION_DO_NOT_ECHO_" + "o" * 80
        missing_ids = [
            f"{reference_secret}-{index}"
            for index in range(DIAGNOSTIC_LIMIT + 1)
        ]
        yaml_text = (
            "data_nodes: []\n"
            "operations:\n"
            f"  - id: {operation_secret}\n"
            f"    input_ids: [{', '.join(missing_ids)}]\n"
            "    output_ids: []\n"
        )

        result = self.assert_stable_rejection(
            load_and_project, yaml_text, "<topic-01-security-references>"
        )

        self.assertEqual(DIAGNOSTIC_LIMIT, len(result.diagnostics))
        self.assertEqual(
            [
                f"operations[0].input_ids[{index}]"
                for index in range(DIAGNOSTIC_LIMIT)
            ],
            [diagnostic.path for diagnostic in result.diagnostics],
        )
        self.assertEqual(
            ["missing-reference"] * DIAGNOSTIC_LIMIT,
            [diagnostic.code for diagnostic in result.diagnostics],
        )
        self.assertEqual(
            [
                "missing data node ID '<redacted>' referenced by '<redacted>'"
            ]
            * DIAGNOSTIC_LIMIT,
            [diagnostic.message for diagnostic in result.diagnostics],
        )
        self.assert_no_input_fragment(
            result, reference_secret, operation_secret
        )


if __name__ == "__main__":
    unittest.main()
