import contextlib
import io
import json
from pathlib import Path
import socket
import sys
import unittest
from unittest import mock

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import cli  # noqa: E402
import fixture  # noqa: E402


def invoke(argv):
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = cli.main(argv)
    return exit_code, stdout.getvalue()


class CliTests(unittest.TestCase):
    def test_scenario_candidate_type_size_and_seed_are_exposed(self):
        exit_code, output = invoke(
            [
                "--scenario",
                fixture.SCENARIO_TEAM,
                "--candidate-type",
                "custom-unit",
                "--candidate-type",
                "contract-unit",
                "--size",
                "4",
                "--seed",
                "17",
            ]
        )

        self.assertEqual(exit_code, 0)
        result = json.loads(output)
        self.assertEqual(
            result["parameters"],
            {
                "scenarios": [fixture.SCENARIO_TEAM],
                "candidate_types": ["custom-unit", "contract-unit"],
                "size": 4,
                "seed": 17,
            },
        )
        units = result["scenarios"][fixture.SCENARIO_TEAM]["units"]
        self.assertEqual(len(units), 4)
        self.assertEqual(
            [unit["candidate_type"] for unit in units],
            ["custom-unit", "contract-unit", "custom-unit", "contract-unit"],
        )

    def test_same_parameters_produce_byte_identical_output(self):
        argv = ["--size", "3", "--seed", "23"]

        first_exit, first_output = invoke(argv)
        second_exit, second_output = invoke(argv)

        self.assertEqual(first_exit, 0)
        self.assertEqual(second_exit, 0)
        self.assertEqual(first_output, second_output)
        self.assertTrue(first_output.endswith("\n"))

    def test_execution_does_not_access_network(self):
        network_error = AssertionError("network access is forbidden")
        with (
            mock.patch.object(socket, "socket", side_effect=network_error) as socket_mock,
            mock.patch.object(
                socket, "create_connection", side_effect=network_error
            ) as connection_mock,
            mock.patch.object(
                socket, "getaddrinfo", side_effect=network_error
            ) as address_mock,
        ):
            exit_code, output = invoke(
                [
                    "--scenario",
                    fixture.SCENARIO_PERSONAL,
                    "--candidate-type",
                    "offline-unit",
                    "--size",
                    "2",
                    "--seed",
                    "5",
                ]
            )

        self.assertEqual(exit_code, 0)
        self.assertEqual(json.loads(output)["parameters"]["seed"], 5)
        socket_mock.assert_not_called()
        connection_mock.assert_not_called()
        address_mock.assert_not_called()

    def test_negative_size_is_rejected_as_usage_error(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as raised:
            cli.main(["--size", "-1"])

        self.assertEqual(raised.exception.code, 2)
        self.assertIn("size must be non-negative", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
