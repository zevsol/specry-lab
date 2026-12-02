"""cli.py 的单元测试：验证选择单一事实源、并列运行全部事实源，以及未知选项的可读错误。"""

import importlib
import io
import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixture、runner 与 cli 模块。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import cli  # noqa: E402
import fixture  # noqa: E402
import runner  # noqa: E402


class ParserTests(unittest.TestCase):
    """验证解析器的默认值、可选事实源与输出格式。"""

    def test_default_paradigm_is_all(self):
        args = cli.build_parser().parse_args([])
        self.assertEqual(args.paradigm, cli.ALL)

    def test_accepts_each_single_paradigm(self):
        for name in cli.PARADIGM_NAMES:
            args = cli.build_parser().parse_args(["--paradigm", name])
            self.assertEqual(args.paradigm, name)

    def test_accepts_all_paradigm(self):
        args = cli.build_parser().parse_args(["--paradigm", "all"])
        self.assertEqual(args.paradigm, cli.ALL)

    def test_default_format_is_text(self):
        args = cli.build_parser().parse_args([])
        self.assertEqual(args.format, "text")

    def test_accepts_json_format(self):
        args = cli.build_parser().parse_args(["--format", "json"])
        self.assertEqual(args.format, "json")

    def test_choices_match_runner_paradigm_names(self):
        self.assertEqual(cli.PARADIGM_NAMES, runner.PARADIGM_NAMES)
        self.assertEqual(set(cli.PARADIGM_CHOICES), set(runner.PARADIGM_NAMES) | {cli.ALL})


class SingleParadigmTests(unittest.TestCase):
    """验证选择单一事实源时只运行该事实源，且结果与全量对照中的同名事实源一致。"""

    def test_single_paradigm_runs_only_that_paradigm(self):
        report = cli.build_report(("json_graph",))
        self.assertEqual(tuple(o.paradigm for o in report.paradigms), ("json_graph",))

    def test_single_paradigm_matches_full_report_outcome(self):
        for name in cli.PARADIGM_NAMES:
            single = cli.build_report((name,))
            full = cli.build_report(cli.PARADIGM_NAMES)
            self.assertEqual(single.paradigms[0].as_dict(), full.outcome(name).as_dict())

    def test_single_paradigm_cli_returns_zero(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        code = cli.run(["--paradigm", "conversation_log"], stdout=stdout, stderr=stderr)
        self.assertEqual(code, cli.EXIT_OK)
        self.assertEqual(stderr.getvalue(), "")
        self.assertIn("conversation_log", stdout.getvalue())


class AllParadigmsTests(unittest.TestCase):
    """验证并列运行全部事实源时包含三种事实源且顺序确定。"""

    def test_all_paradigms_run_side_by_side(self):
        report = cli.build_report(cli.PARADIGM_NAMES)
        self.assertEqual(
            tuple(o.paradigm for o in report.paradigms), tuple(cli.PARADIGM_NAMES)
        )

    def test_default_cli_runs_all_and_lists_each_paradigm(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        code = cli.run([], stdout=stdout, stderr=stderr)
        self.assertEqual(code, cli.EXIT_OK)
        text = stdout.getvalue()
        for name in cli.PARADIGM_NAMES:
            self.assertIn(name, text)
        self.assertEqual(stderr.getvalue(), "")

    def test_default_report_matches_runner_comparison(self):
        self.assertEqual(
            cli.build_report(cli.PARADIGM_NAMES).as_dict(),
            runner.run_comparison().as_dict(),
        )


class JsonOutputTests(unittest.TestCase):
    """验证 JSON 输出可解析、可重复且包含并列的事实源列表。"""

    def test_json_output_is_deterministic_and_serializable(self):
        first = io.StringIO()
        second = io.StringIO()
        cli.run(["--format", "json"], stdout=first, stderr=io.StringIO())
        cli.run(["--format", "json"], stdout=second, stderr=io.StringIO())
        self.assertEqual(first.getvalue(), second.getvalue())

        payload = json.loads(first.getvalue())
        self.assertEqual(payload["paradigm_order"], list(cli.PARADIGM_NAMES))
        self.assertEqual(payload["fixture_version"], fixture.FIXTURE_VERSION)
        self.assertGreater(len(payload["paradigms"]), 0)


class UnknownOptionTests(unittest.TestCase):
    """验证未知参数名与未知事实源名都返回可读错误和非零退出码。"""

    def test_unknown_flag_returns_readable_error(self):
        stderr = io.StringIO()
        code = cli.run(["--bogus"], stdout=io.StringIO(), stderr=stderr)
        self.assertEqual(code, cli.EXIT_USAGE)
        message = stderr.getvalue()
        self.assertIn("错误", message)
        self.assertIn("unrecognized arguments", message)
        self.assertIn("--bogus", message)

    def test_unknown_paradigm_returns_readable_error(self):
        stderr = io.StringIO()
        code = cli.run(["--paradigm", "bogus"], stdout=io.StringIO(), stderr=stderr)
        self.assertEqual(code, cli.EXIT_USAGE)
        message = stderr.getvalue()
        self.assertIn("错误", message)
        self.assertIn("invalid choice", message)
        self.assertIn("bogus", message)
        # 错误信息应列出合法选项，便于用户改正。
        for name in cli.PARADIGM_NAMES:
            self.assertIn(name, message)

    def test_unknown_option_prints_nothing_to_stdout(self):
        stdout = io.StringIO()
        code = cli.run(["--paradigm", "bogus"], stdout=stdout, stderr=io.StringIO())
        self.assertEqual(code, cli.EXIT_USAGE)
        self.assertEqual(stdout.getvalue(), "")


class CliNoNetworkTests(unittest.TestCase):
    """验证 CLI 源码不引入网络依赖，且运行过程不产生任何网络调用。"""

    def test_source_has_no_network_imports(self):
        source = Path(cli.__file__).read_text(encoding="utf-8")
        forbidden = (
            "import socket",
            "import urllib",
            "import http",
            "import requests",
            "urlopen",
            "socket.socket",
        )
        for token in forbidden:
            self.assertNotIn(token, source)

    def test_running_cli_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：CLI 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            code = cli.run([], stdout=io.StringIO(), stderr=io.StringIO())
            self.assertEqual(code, cli.EXIT_OK)

    def test_module_import_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：CLI 导入不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            reloaded = importlib.reload(cli)
            self.assertEqual(reloaded.EXIT_OK, cli.EXIT_OK)
            self.assertEqual(reloaded.PARADIGM_NAMES, runner.PARADIGM_NAMES)


if __name__ == "__main__":
    unittest.main()
