"""pipeline.py 的失败注入测试：覆盖中间动作失败、短路与替换一步的影响。

与 happy path 轨迹对照：短路后的轨迹应是完整轨迹的前缀，连接顺序保持不变。
注入的 Mock 动作与真实实现一样是**可替换假设**，仅用于验证 Pipeline 机制。
"""

import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixtures 与 pipeline 模块。
_TOPOLOGY_LAB = Path(__file__).resolve().parents[1]
if str(_TOPOLOGY_LAB) not in sys.path:
    sys.path.insert(0, str(_TOPOLOGY_LAB))

import fixtures  # noqa: E402
import pipeline  # noqa: E402


def _action_spec(name):
    return {action.name: action for action in fixtures.build_action_table()}[name]


def _stage_with_fn(name, fn):
    """复用动作表声明的输入/输出键，仅替换作用函数。"""
    spec = _action_spec(name)
    return pipeline.Stage(
        name=spec.name,
        inputs=spec.inputs,
        outputs=spec.outputs,
        fn=fn,
    )


def _pipe_replacing(name, fn):
    """构造默认管道后，把指定阶段替换为注入的 Mock 动作。"""
    pipe = pipeline.build_default_pipeline()
    pipe.replace_stage(name, _stage_with_fn(name, fn))
    return pipe


class IntermediateActionFailureTests(unittest.TestCase):
    """中间动作抛异常时，管道应记录失败并短路后续阶段。"""

    def test_intermediate_exception_short_circuits_downstream(self):
        def _boom(state):
            raise RuntimeError("注入的中间动作失败")

        result = _pipe_replacing("summarize_fragment", _boom).run_on_fresh(
            "def f():\n    pass\n"
        )

        self.assertFalse(result.ok)
        self.assertIn("summarize_fragment", result.error)
        self.assertIn("注入的中间动作失败", result.error)
        self.assertEqual(
            tuple(trace.name for trace in result.trajectory),
            ("parse_code", "classify_fragment"),
        )

    def test_downstream_stage_not_called_after_failure(self):
        downstream = mock.Mock(return_value=None)

        def _boom(state):
            raise RuntimeError("boom")

        pipe = _pipe_replacing("classify_fragment", _boom)
        pipe.replace_stage(
            "suggest_tests", _stage_with_fn("suggest_tests", downstream)
        )
        pipe.run_on_fresh("def f():\n    pass\n")

        downstream.assert_not_called()

    def test_final_state_omits_unfinished_outputs(self):
        def _boom(state):
            raise RuntimeError("boom")

        result = _pipe_replacing("summarize_fragment", _boom).run_on_fresh(
            "def f():\n    pass\n"
        )

        self.assertIn("fragment_kind", result.final_state)
        self.assertNotIn("summary", result.final_state)
        self.assertNotIn("tests", result.final_state)
        self.assertIn("error", result.final_state)


class ShortCircuitTests(unittest.TestCase):
    """任一阶段写入 error 即短路，不再执行后续阶段。"""

    def test_state_error_short_circuits_remaining_stages(self):
        def _fail(state):
            state.set("error", "注入的分支失败")

        result = _pipe_replacing("classify_fragment", _fail).run_on_fresh(
            "def f():\n    pass\n"
        )

        self.assertFalse(result.ok)
        self.assertEqual(result.error, "注入的分支失败")
        self.assertEqual(
            tuple(trace.name for trace in result.trajectory),
            ("parse_code", "classify_fragment"),
        )

    def test_short_circuit_stops_before_later_stages_run(self):
        later = mock.Mock(return_value=None)

        def _fail(state):
            state.set("error", "短路")

        pipe = _pipe_replacing("summarize_fragment", _fail)
        pipe.replace_stage("suggest_tests", _stage_with_fn("suggest_tests", later))
        pipe.replace_stage("validate_input", _stage_with_fn("validate_input", later))

        result = pipe.run_on_fresh("def f():\n    pass\n")

        later.assert_not_called()
        self.assertFalse(result.ok)


class StepReplacementTests(unittest.TestCase):
    """替换一步动作时，只有该步与其下游消费者受到影响。"""

    def test_replacing_classify_redirects_downstream_branch(self):
        def _always_class(state):
            state.set("fragment_kind", "class")

        # 输入本应被判定为 unknown 而失败；替换后 classify 强制为 class。
        result = _pipe_replacing("classify_fragment", _always_class).run_on_fresh(
            "print(1)"
        )

        self.assertTrue(result.ok)
        self.assertEqual(result.final_state["fragment_kind"], "class")
        self.assertIn("class", result.final_state["summary"])
        self.assertEqual(result.final_state["tests"], ["test_class_happy_path"])

    def test_replacement_does_not_change_upstream_trace(self):
        original = pipeline.build_default_pipeline().run_on_fresh("print(1)")

        def _always_class(state):
            state.set("fragment_kind", "class")

        replaced = _pipe_replacing("classify_fragment", _always_class).run_on_fresh(
            "print(1)"
        )

        orig_by_name = {t.name: t for t in original.trajectory}
        repl_by_name = {t.name: t for t in replaced.trajectory}

        # 上游 parse_code 完全不受替换影响。
        self.assertEqual(orig_by_name["parse_code"], repl_by_name["parse_code"])
        # 替换步之后的下游消费者改变了输入，轨迹也应不同。
        self.assertNotEqual(
            orig_by_name["summarize_fragment"].inputs,
            repl_by_name["summarize_fragment"].inputs,
        )

    def test_replace_unknown_stage_raises(self):
        pipe = pipeline.build_default_pipeline()
        with self.assertRaises(KeyError):
            pipe.replace_stage("no_such_stage", _stage_with_fn("parse_code", lambda s: None))


class TrajectoryComparisonTests(unittest.TestCase):
    """失败/短路轨迹与 happy path 轨迹对照。"""

    def test_failure_trajectory_is_prefix_of_happy_path(self):
        happy = pipeline.build_default_pipeline().run_on_fresh("def f():\n    pass\n")

        def _boom(state):
            raise RuntimeError("boom")

        failed = _pipe_replacing("suggest_tests", _boom).run_on_fresh(
            "def f():\n    pass\n"
        )

        happy_names = tuple(trace.name for trace in happy.trajectory)
        failed_names = tuple(trace.name for trace in failed.trajectory)
        self.assertEqual(failed_names, happy_names[: len(failed_names)])
        self.assertLess(len(failed_names), len(happy_names))

    def test_connection_order_unchanged_by_short_circuit(self):
        happy = pipeline.build_default_pipeline().run_on_fresh("def f():\n    pass\n")

        def _boom(state):
            raise RuntimeError("boom")

        failed = _pipe_replacing("summarize_fragment", _boom).run_on_fresh(
            "def f():\n    pass\n"
        )

        self.assertEqual(failed.connection_order, happy.connection_order)
        self.assertEqual(
            failed.connection_order,
            (
                "parse_code",
                "classify_fragment",
                "summarize_fragment",
                "suggest_tests",
                "validate_input",
            ),
        )

    def test_prefix_indices_are_contiguous(self):
        def _boom(state):
            raise RuntimeError("boom")

        failed = _pipe_replacing("suggest_tests", _boom).run_on_fresh(
            "def f():\n    pass\n"
        )
        self.assertEqual(
            [trace.index for trace in failed.trajectory],
            list(range(len(failed.trajectory))),
        )


class FailureNoNetworkTests(unittest.TestCase):
    """失败路径同样不产生网络调用。"""

    def test_failure_path_does_not_touch_network(self):
        def _boom(state):
            raise RuntimeError("boom")

        pipe = _pipe_replacing("summarize_fragment", _boom)

        def _no_socket(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：pipeline 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_no_socket):
            result = pipe.run_on_fresh("def f():\n    pass\n")
            self.assertFalse(result.ok)


if __name__ == "__main__":
    unittest.main()
