"""pipeline.py 的单元测试：验证顺序状态传递、阶段轨迹与连接顺序。"""

import json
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


class PipelineConnectionTests(unittest.TestCase):
    """验证 Pipeline 的连接顺序固定且与共享动作表一致。"""

    def test_default_connection_order_matches_action_table(self):
        pipe = pipeline.build_default_pipeline()
        expected = tuple(action.name for action in fixtures.build_action_table())
        self.assertEqual(pipe.connection_order, expected)

    def test_connection_order_is_the_expected_sequence(self):
        pipe = pipeline.build_default_pipeline()
        self.assertEqual(
            pipe.connection_order,
            (
                "parse_code",
                "classify_fragment",
                "summarize_fragment",
                "suggest_tests",
                "validate_input",
            ),
        )

    def test_add_stage_appends_to_connection_order(self):
        pipe = pipeline.build_default_pipeline()
        pipe.add_stage(
            pipeline.Stage(
                name="extra",
                inputs=("tests",),
                outputs=("extra_out",),
                fn=lambda state: state.set("extra_out", 1),
            )
        )
        self.assertEqual(pipe.connection_order[-1], "extra")
        self.assertEqual(len(pipe.connection_order), 6)


class PipelineRunTests(unittest.TestCase):
    """验证正常流转与失败/边界路径的最终状态。"""

    def _run(self, sample):
        return pipeline.build_default_pipeline().run(fixtures.fresh_state(), sample.raw)

    def test_function_happy_path(self):
        sample = fixtures.build_sample_inputs()[0]
        result = self._run(sample)
        self.assertTrue(result.ok)
        self.assertEqual(result.error, "")
        self.assertEqual(result.final_state["fragment_kind"], "function")
        self.assertEqual(result.final_state["tests"], ["test_function_happy_path"])
        self.assertIn("function", result.final_state["summary"])
        self.assertNotIn("error", result.final_state)

    def test_class_happy_path(self):
        sample = fixtures.build_sample_inputs()[1]
        result = self._run(sample)
        self.assertTrue(result.ok)
        self.assertEqual(result.final_state["fragment_kind"], "class")
        self.assertEqual(result.final_state["tests"], ["test_class_happy_path"])
        self.assertNotIn("error", result.final_state)

    def test_empty_input_fails_with_readable_error(self):
        sample = fixtures.build_sample_inputs()[2]
        result = self._run(sample)
        self.assertFalse(result.ok)
        self.assertIn("空输入", result.error)
        self.assertEqual(result.final_state["fragment_kind"], "unknown")
        self.assertEqual(result.final_state["tests"], [])

    def test_unknown_input_fails_with_readable_error(self):
        sample = fixtures.build_sample_inputs()[3]
        result = self._run(sample)
        self.assertFalse(result.ok)
        self.assertIn("未知片段", result.error)
        self.assertEqual(result.final_state["fragment_kind"], "unknown")
        self.assertEqual(result.final_state["tests"], [])


class PipelineTrajectoryTests(unittest.TestCase):
    """验证阶段轨迹记录顺序状态传递与每阶段消费/产出的键值。"""

    def test_trajectory_records_every_stage_in_order(self):
        pipe = pipeline.build_default_pipeline()
        result = pipe.run_on_fresh("def f():\n    pass\n")
        self.assertEqual(
            tuple(trace.name for trace in result.trajectory),
            pipe.connection_order,
        )
        self.assertEqual(
            [trace.index for trace in result.trajectory],
            list(range(len(pipe.connection_order))),
        )

    def test_state_passing_feeds_outputs_into_next_inputs(self):
        pipe = pipeline.build_default_pipeline()
        result = pipe.run_on_fresh("def f():\n    pass\n")
        traces = {trace.name: trace for trace in result.trajectory}

        self.assertEqual(
            traces["classify_fragment"].inputs["normalized"],
            traces["parse_code"].outputs["normalized"],
        )
        self.assertEqual(
            traces["summarize_fragment"].inputs["fragment_kind"],
            traces["classify_fragment"].outputs["fragment_kind"],
        )
        self.assertEqual(
            traces["suggest_tests"].inputs["summary"],
            traces["summarize_fragment"].outputs["summary"],
        )

    def test_trajectory_outputs_match_declared_keys(self):
        pipe = pipeline.build_default_pipeline()
        result = pipe.run_on_fresh("def f():\n    pass\n")
        table = {action.name: action for action in fixtures.build_action_table()}
        for trace in result.trajectory:
            spec = table[trace.name]
            self.assertEqual(set(trace.outputs.keys()), set(spec.outputs))

    def test_validate_stage_only_sets_error_on_failure(self):
        happy = pipeline.build_default_pipeline().run_on_fresh("def f():\n    pass\n")
        traces = {trace.name: trace for trace in happy.trajectory}
        self.assertIsNone(traces["validate_input"].outputs["error"])

        failed = pipeline.build_default_pipeline().run_on_fresh("")
        traces = {trace.name: trace for trace in failed.trajectory}
        self.assertIsNotNone(traces["validate_input"].outputs["error"])


class PipelineDeterminismTests(unittest.TestCase):
    """验证运行结果确定、可序列化且状态相互隔离。"""

    def test_run_is_deterministic(self):
        pipe = pipeline.build_default_pipeline()
        raw = "class A:\n    pass\n"
        self.assertEqual(
            pipe.run_on_fresh(raw).as_dict(),
            pipe.run_on_fresh(raw).as_dict(),
        )

    def test_serialization_is_json_friendly(self):
        pipe = pipeline.build_default_pipeline()
        result = pipe.run_on_fresh("def f():\n    pass\n")
        payload = json.dumps(result.as_dict(), sort_keys=True)
        self.assertIn("connection_order", payload)
        self.assertIn("trajectory", payload)

    def test_fresh_state_isolation(self):
        pipe = pipeline.build_default_pipeline()
        first = pipe.run_on_fresh("def f():\n    pass\n")
        second = pipe.run_on_fresh("print(1)")
        self.assertTrue(first.ok)
        self.assertFalse(second.ok)
        self.assertEqual(first.final_state["fragment_kind"], "function")
        self.assertEqual(second.final_state["fragment_kind"], "unknown")


class PipelineNoNetworkTests(unittest.TestCase):
    """验证构建与运行管道不产生任何网络调用。"""

    def test_running_pipeline_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：pipeline 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            pipe = pipeline.build_default_pipeline()
            result = pipe.run_on_fresh("def f():\n    pass\n")
            self.assertTrue(result.ok)


if __name__ == "__main__":
    unittest.main()
