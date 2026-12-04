import importlib
import sys
import unittest
from pathlib import Path
from unittest import mock


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

load_alias_document = importlib.import_module(
    "alias_深度与展开上限"
).load_document
from topic_02_boundary_combinations import (
    ALIAS_DEPTH_LIMIT,
    ALIAS_EXPANSION_LIMIT,
    load_and_project,
)
from 重复_mapping_key_的拒绝与定位 import INPUT_BYTE_LIMIT


def load_with_limits(yaml_text, source):
    return load_alias_document(
        yaml_text,
        source,
        max_alias_depth=ALIAS_DEPTH_LIMIT,
        max_alias_expansions=ALIAS_EXPANSION_LIMIT,
    )


ENTRY_POINTS = (
    ("alias-loader", load_with_limits),
    ("composed-loader", load_and_project),
)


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


class Topic02SecurityRegressionTests(unittest.TestCase):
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
        rendered = repr(result)
        for fragment in fragments:
            self.assertNotIn(fragment, rendered)

    def test_malicious_and_malformed_yaml_never_executes_or_echoes_payload(self):
        secret = "SPIKE06_TOPIC02_DO_NOT_EXECUTE_OR_ECHO_a41c"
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
            observed = []
            source = f"<topic-02-security-{case_name}>"
            for entry_name, entry_point in ENTRY_POINTS:
                with self.subTest(case=case_name, entry=entry_name):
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
                    self.assertGreaterEqual(diagnostic.line, 1)
                    self.assertGreaterEqual(diagnostic.column, 1)
                    self.assert_no_input_fragment(
                        result, secret, "!!python/object/apply", "os.system"
                    )
                    observed.append(diagnostic_tuples(result))
            self.assertEqual(observed[0], observed[1])

    def test_oversized_input_has_one_stable_generic_diagnostic(self):
        secret = "SPIKE06_TOPIC02_OVERSIZE_DO_NOT_ECHO_77d2"
        yaml_text = (
            "data_nodes: []\noperations: []\npadding: "
            + secret
            + "x" * INPUT_BYTE_LIMIT
            + "\n"
        )
        self.assertGreater(len(yaml_text.encode("utf-8")), INPUT_BYTE_LIMIT)

        for entry_name, entry_point in ENTRY_POINTS:
            with self.subTest(entry=entry_name):
                result = self.assert_stable_rejection(
                    entry_point, yaml_text, "<topic-02-security-oversized>"
                )

                self.assertEqual(
                    [
                        (
                            "input-too-large",
                            "",
                            f"input exceeds {INPUT_BYTE_LIMIT}-byte limit",
                            "<topic-02-security-oversized>",
                            1,
                            1,
                        )
                    ],
                    diagnostic_tuples(result),
                )
                self.assert_no_input_fragment(result, secret, "x" * 128)

    def test_overdeep_alias_redacts_overlong_path_and_anchor(self):
        path_secret = "SPIKE06_TOPIC02_DEPTH_PATH_" + "p" * 80
        anchor_secret = "SPIKE06_TOPIC02_DEPTH_ANCHOR_" + "a" * 80
        anchor_0 = f"{anchor_secret}-0"
        anchor_1 = f"{anchor_secret}-1"
        anchor_2 = f"{anchor_secret}-2"
        yaml_text = (
            "aliases:\n"
            f"  {path_secret}:\n"
            f"    level_0: &{anchor_0} {{value: ok}}\n"
            f"    level_1: &{anchor_1}\n"
            f"      next: *{anchor_0}\n"
            f"    level_2: &{anchor_2}\n"
            f"      next: *{anchor_1}\n"
            f"    use: *{anchor_2}\n"
        )

        for entry_name, entry_point in ENTRY_POINTS:
            with self.subTest(entry=entry_name):
                result = self.assert_stable_rejection(
                    entry_point, yaml_text, "<topic-02-security-depth>"
                )

                self.assertEqual(
                    [
                        (
                            "alias-depth-exceeded",
                            "aliases.<redacted>.use",
                            "alias depth 3 exceeds limit 2",
                            "<topic-02-security-depth>",
                            8,
                            10,
                        )
                    ],
                    diagnostic_tuples(result),
                )
                self.assert_no_input_fragment(
                    result, path_secret, anchor_secret
                )

    def test_expansion_limit_redacts_overlong_path_and_anchor(self):
        path_secret = "SPIKE06_TOPIC02_EXPANSION_PATH_" + "p" * 80
        anchor_secret = "SPIKE06_TOPIC02_EXPANSION_ANCHOR_" + "a" * 80
        yaml_text = (
            "aliases:\n"
            f"  {path_secret}:\n"
            f"    base: &{anchor_secret} [a, b]\n"
            "    root:\n"
            + "".join(
                f"      - *{anchor_secret}\n"
                for _ in range(ALIAS_EXPANSION_LIMIT + 1)
            )
        )

        for entry_name, entry_point in ENTRY_POINTS:
            with self.subTest(entry=entry_name):
                result = self.assert_stable_rejection(
                    entry_point, yaml_text, "<topic-02-security-expansion>"
                )

                self.assertEqual(
                    [
                        (
                            "alias-expansion-exceeded",
                            "aliases.<redacted>.root[6]",
                            "alias expansion 7 exceeds limit 6",
                            "<topic-02-security-expansion>",
                            11,
                            9,
                        )
                    ],
                    diagnostic_tuples(result),
                )
                self.assert_no_input_fragment(
                    result, path_secret, anchor_secret
                )


if __name__ == "__main__":
    unittest.main()
