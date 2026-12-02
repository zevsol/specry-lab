"""shell_adapters.py 的单元测试：验证四类壳子适配与转换点对照。

四类壳子（命令请求/响应、逐轮对话、图节点选择、IDE 检查事件）都只消费同一内部
能力 ``analyze_fragment``，因此本文件既验证每类壳子的正常/失败/边界路径，也验证
「外部消息 → 内部调用 → 外部响应」所需的转换点声明稳定、可对照。壳子形状与转换点
均为**可替换假设**，不是产品形态清单。
"""

import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 shell_adapters 模块。
_TOPOLOGY_LAB = Path(__file__).resolve().parents[1]
if str(_TOPOLOGY_LAB) not in sys.path:
    sys.path.insert(0, str(_TOPOLOGY_LAB))

import shell_adapters as sa  # noqa: E402


class AnalyzeFragmentTests(unittest.TestCase):
    """内部能力：四类壳子共享的核心，语义与共享动作词汇等价。"""

    def test_function_fragment(self):
        result = sa.analyze_fragment("def add(a, b):\n    return a + b\n")
        self.assertEqual(result["fragment_kind"], "function")
        self.assertEqual(result["tests"], ["test_function_happy_path"])
        self.assertEqual(result["error"], "")

    def test_class_fragment(self):
        result = sa.analyze_fragment("class Counter:\n    pass\n")
        self.assertEqual(result["fragment_kind"], "class")
        self.assertEqual(result["tests"], ["test_class_happy_path"])
        self.assertEqual(result["error"], "")

    def test_empty_input_fails(self):
        result = sa.analyze_fragment("")
        self.assertEqual(result["fragment_kind"], "unknown")
        self.assertEqual(result["tests"], [])
        self.assertEqual(result["error"], "空输入：无法解析")

    def test_unknown_input_fails(self):
        result = sa.analyze_fragment("print(1)")
        self.assertEqual(result["fragment_kind"], "unknown")
        self.assertEqual(result["tests"], [])
        self.assertEqual(result["error"], "未知片段：无法生成建议")

    def test_core_is_deterministic(self):
        first = sa.analyze_fragment("def f():\n    pass\n")
        second = sa.analyze_fragment("def f():\n    pass\n")
        self.assertEqual(first, second)


class CommandAdapterTests(unittest.TestCase):
    """命令请求/响应：无状态单次往返与失败路径。"""

    def test_happy_path(self):
        result = sa.adapt_command(sa.CommandRequest("analyze", "def f():\n    pass\n"))
        self.assertTrue(result.ok)
        self.assertEqual(result.shell, "command")
        self.assertEqual(result.output["status"], "ok")
        self.assertEqual(result.output["result"]["fragment_kind"], "function")

    def test_empty_payload_fails(self):
        result = sa.adapt_command(sa.CommandRequest("analyze", ""))
        self.assertFalse(result.ok)
        self.assertEqual(result.output["status"], "error")
        self.assertIn("空输入", result.output["result"]["error"])

    def test_unknown_command_short_circuits(self):
        result = sa.adapt_command(sa.CommandRequest("ghost", "x"))
        self.assertFalse(result.ok)
        self.assertIn("未知命令", result.output["error"])
        self.assertNotIn("result", result.output)

    def test_conversion_points_declared(self):
        result = sa.adapt_command(sa.CommandRequest("analyze", "x"))
        self.assertEqual(result.conversion_points, sa.COMMAND_CONVERSION_POINTS)


class DialogueAdapterTests(unittest.TestCase):
    """逐轮对话：多轮聚合、助手轮不参与上下文与失败路径。"""

    def test_single_turn_happy_path(self):
        result = sa.adapt_dialogue((), "def f():\n    pass\n")
        self.assertTrue(result.ok)
        self.assertEqual(result.output["reply"], "已分析该片段。")
        self.assertEqual(
            [turn["role"] for turn in result.output["turns"]],
            ["user", "assistant"],
        )
        self.assertEqual(result.output["result"]["fragment_kind"], "function")

    def test_multi_turn_aggregation(self):
        history = (sa.DialogueTurn("user", "class Counter:"),)
        result = sa.adapt_dialogue(history, "    def __init__(self):\n        self.n = 0")
        self.assertTrue(result.ok)
        self.assertEqual(result.output["result"]["fragment_kind"], "class")

    def test_assistant_turns_excluded_from_context(self):
        history = (
            sa.DialogueTurn("assistant", "这是之前的结果"),
            sa.DialogueTurn("user", "def f():"),
        )
        result = sa.adapt_dialogue(history, "    pass")
        self.assertTrue(result.ok)
        self.assertEqual(result.output["result"]["fragment_kind"], "function")

    def test_empty_turn_fails_with_readable_reply(self):
        result = sa.adapt_dialogue((), "")
        self.assertFalse(result.ok)
        self.assertEqual(result.output["reply"], "空输入：无法解析")

    def test_conversion_points_declared(self):
        result = sa.adapt_dialogue((), "x")
        self.assertEqual(result.conversion_points, sa.DIALOGUE_CONVERSION_POINTS)


class NodeAdapterTests(unittest.TestCase):
    """图节点选择：节点→动词映射、未知节点与失败路径。"""

    def test_analyze_node_happy_path(self):
        result = sa.adapt_node_selection(
            sa.NodeSelection("node.analyze", "def f():\n    pass\n")
        )
        self.assertTrue(result.ok)
        self.assertEqual(result.output["verb"], "analyze")
        self.assertEqual(result.output["result"]["fragment_kind"], "function")

    def test_analyze_node_failure(self):
        result = sa.adapt_node_selection(sa.NodeSelection("node.analyze", "print(1)"))
        self.assertFalse(result.ok)
        self.assertIn("未知片段", result.output["result"]["error"])

    def test_inspect_node_does_not_invoke_core(self):
        result = sa.adapt_node_selection(
            sa.NodeSelection("node.inspect", "anything")
        )
        self.assertTrue(result.ok)
        self.assertEqual(result.output["verb"], "inspect")
        self.assertEqual(result.output["payload"], "anything")
        self.assertNotIn("result", result.output)

    def test_unknown_node_short_circuits(self):
        result = sa.adapt_node_selection(sa.NodeSelection("node.ghost", "x"))
        self.assertFalse(result.ok)
        self.assertIn("未知节点", result.output["error"])

    def test_conversion_points_declared(self):
        result = sa.adapt_node_selection(sa.NodeSelection("node.analyze", "x"))
        self.assertEqual(result.conversion_points, sa.NODE_CONVERSION_POINTS)


class IdeAdapterTests(unittest.TestCase):
    """IDE 检查事件：事件分派、文档同步、诊断映射与失败路径。"""

    def test_check_happy_path_emits_info_diagnostic(self):
        result = sa.adapt_ide_event(
            sa.IdeEvent("workspace/check", "file:///a.py", "def f():\n    pass\n")
        )
        self.assertTrue(result.ok)
        diagnostics = result.output["diagnostics"]
        self.assertEqual(len(diagnostics), 1)
        self.assertEqual(diagnostics[0]["severity"], "info")
        self.assertIn("function", diagnostics[0]["message"])

    def test_check_failure_emits_error_diagnostic(self):
        result = sa.adapt_ide_event(
            sa.IdeEvent("workspace/check", "file:///a.py", "")
        )
        self.assertFalse(result.ok)
        diagnostics = result.output["diagnostics"]
        self.assertEqual(len(diagnostics), 1)
        self.assertEqual(diagnostics[0]["severity"], "error")
        self.assertIn("空输入", diagnostics[0]["message"])

    def test_did_change_syncs_document_without_diagnostics(self):
        result = sa.adapt_ide_event(
            sa.IdeEvent("textDocument/didChange", "file:///a.py", "print(1)")
        )
        self.assertTrue(result.ok)
        self.assertEqual(result.output["diagnostics"], [])

    def test_did_open_syncs_document_without_diagnostics(self):
        result = sa.adapt_ide_event(
            sa.IdeEvent("textDocument/didOpen", "file:///a.py", "class A:\n    pass\n")
        )
        self.assertTrue(result.ok)
        self.assertEqual(result.output["diagnostics"], [])

    def test_unknown_event_short_circuits(self):
        result = sa.adapt_ide_event(
            sa.IdeEvent("ghost/event", "file:///a.py", "x")
        )
        self.assertFalse(result.ok)
        self.assertIn("未知事件", result.output["error"])

    def test_diagnostic_range_covers_multiline_document(self):
        text = "def f():\n    pass\n"
        result = sa.adapt_ide_event(
            sa.IdeEvent("workspace/check", "file:///a.py", text)
        )
        rng = result.output["diagnostics"][0]["range"]
        self.assertEqual(rng["start"], {"line": 0, "character": 0})
        self.assertEqual(rng["end"], {"line": 1, "character": 8})

    def test_conversion_points_declared(self):
        result = sa.adapt_ide_event(
            sa.IdeEvent("textDocument/didOpen", "file:///a.py", "x")
        )
        self.assertEqual(result.conversion_points, sa.IDE_CONVERSION_POINTS)


class ConversionPointComparisonTests(unittest.TestCase):
    """四类壳子的转换点对照：声明稳定、覆盖全部壳子且数量可对比。"""

    def test_comparison_covers_all_shells(self):
        table = sa.compare_conversion_points()
        self.assertEqual(set(table.keys()), {"command", "dialogue", "node", "ide"})

    def test_counts_reflect_shape_extra_work(self):
        table = sa.compare_conversion_points()
        self.assertEqual(table["command"]["count"], 4)
        self.assertEqual(table["dialogue"]["count"], 5)
        self.assertEqual(table["node"]["count"], 5)
        self.assertEqual(table["ide"]["count"], 5)

    def test_conversion_points_constant_is_stable(self):
        self.assertEqual(sa.CONVERSION_POINTS["command"], sa.COMMAND_CONVERSION_POINTS)
        self.assertEqual(sa.CONVERSION_POINTS["dialogue"], sa.DIALOGUE_CONVERSION_POINTS)
        self.assertEqual(sa.CONVERSION_POINTS["node"], sa.NODE_CONVERSION_POINTS)
        self.assertEqual(sa.CONVERSION_POINTS["ide"], sa.IDE_CONVERSION_POINTS)

    def test_every_adapter_uses_invoke_core(self):
        for points in sa.CONVERSION_POINTS.values():
            self.assertIn("invoke_core", points)


class ShellAdaptersDeterminismTests(unittest.TestCase):
    """四类壳子的适配结果确定且可 JSON 序列化。"""

    def _all_results(self):
        return [
            sa.adapt_command(sa.CommandRequest("analyze", "def f():\n    pass\n")),
            sa.adapt_dialogue((), "def f():\n    pass\n"),
            sa.adapt_node_selection(sa.NodeSelection("node.analyze", "def f():\n    pass\n")),
            sa.adapt_ide_event(sa.IdeEvent("workspace/check", "file:///a.py", "def f():\n    pass\n")),
        ]

    def test_adaptations_are_deterministic(self):
        for first, second in zip(self._all_results(), self._all_results()):
            self.assertEqual(first, second)
            self.assertEqual(first.as_dict(), second.as_dict())

    def test_adaptations_are_json_friendly(self):
        for result in self._all_results():
            payload = json.dumps(result.as_dict(), sort_keys=True)
            self.assertIn("conversion_points", payload)

    def test_injected_core_is_used(self):
        seen = {}

        def spy_core(raw):
            seen["raw"] = raw
            return {"fragment_kind": "function", "summary": "s", "tests": [], "error": ""}

        result = sa.adapt_command(sa.CommandRequest("analyze", "payload-x"), core=spy_core)
        self.assertEqual(seen["raw"], "payload-x")
        self.assertEqual(result.output["result"]["fragment_kind"], "function")


class ShellAdaptersNoNetworkTests(unittest.TestCase):
    """四类壳子适配与对照均不产生网络调用。"""

    def test_adapters_do_not_touch_network(self):
        def _no_socket(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：shell_adapters 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_no_socket):
            sa.adapt_command(sa.CommandRequest("analyze", "def f():\n    pass\n"))
            sa.adapt_dialogue((), "def f():\n    pass\n")
            sa.adapt_node_selection(sa.NodeSelection("node.analyze", "def f():\n    pass\n"))
            sa.adapt_ide_event(sa.IdeEvent("workspace/check", "file:///a.py", "def f():\n    pass\n"))
            table = sa.compare_conversion_points()
            self.assertEqual(set(table.keys()), {"command", "dialogue", "node", "ide"})


if __name__ == "__main__":
    unittest.main()
