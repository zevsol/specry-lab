"""blackboard.py 的单元测试：验证共享状态写入、订阅、事件消费与消费轨迹。"""

import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixtures 与 blackboard 模块。
_TOPOLOGY_LAB = Path(__file__).resolve().parents[1]
if str(_TOPOLOGY_LAB) not in sys.path:
    sys.path.insert(0, str(_TOPOLOGY_LAB))

import blackboard  # noqa: E402
import fixtures  # noqa: E402


class BlackboardSubscriptionTests(unittest.TestCase):
    """验证订阅注册、共享状态写入与事件消费的基础机制。"""

    def test_default_subscribers_match_action_table(self):
        board = blackboard.build_default_blackboard()
        expected = tuple(action.name for action in fixtures.build_action_table())
        self.assertEqual(board.subscribers, expected)

    def test_write_updates_shared_state_and_emits_event(self):
        board = blackboard.Blackboard()
        board.write("x", 1)
        self.assertEqual(board.result().final_state["x"], 1)
        self.assertIn("x", board.result().event_log)

    def test_subscriber_consumes_emitted_event_and_records_trace(self):
        board = blackboard.Blackboard()
        calls = []

        def handler(state):
            calls.append(state.get("x"))
            state.set("y", state.get("x") * 2)

        board.subscribe(blackboard.Subscriber("doubler", ("x",), ("y",), handler))
        board.write("x", 21)
        result = board.result()

        self.assertEqual(calls, [21])
        self.assertEqual(result.final_state["y"], 42)
        self.assertEqual(result.event_log, ("x", "y"))
        self.assertEqual(len(result.trajectory), 1)

        record = result.trajectory[0]
        self.assertEqual(record.event, "x")
        self.assertEqual(record.subscriber, "doubler")
        self.assertEqual(record.inputs, {"x": 21})
        self.assertEqual(record.outputs, {"y": 42})

    def test_subscriber_waits_for_all_subscribed_inputs(self):
        board = blackboard.Blackboard()

        def handler(state):
            state.set("z", state.get("x") + state.get("y"))

        board.subscribe(blackboard.Subscriber("adder", ("x", "y"), ("z",), handler))
        board.write("x", 1)
        self.assertEqual(len(board.result().trajectory), 0)

        board.write("y", 2)
        self.assertEqual(len(board.result().trajectory), 1)
        self.assertEqual(board.result().final_state["z"], 3)

    def test_validate_subscribes_to_fragment_kind_explicitly(self):
        result = blackboard.build_default_blackboard().run("def f():\n    pass\n")
        validate = {r.subscriber: r for r in result.trajectory}["validate_input"]
        self.assertEqual(set(validate.inputs.keys()), {"raw", "fragment_kind"})


class BlackboardRunTests(unittest.TestCase):
    """验证正常流转与失败/边界路径的最终状态。"""

    def _run(self, sample):
        return blackboard.build_default_blackboard().run(sample.raw)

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


class BlackboardTrajectoryTests(unittest.TestCase):
    """验证消费轨迹按事件触发顺序记录订阅者及其消费/产出的键值。"""

    def _records(self, raw):
        result = blackboard.build_default_blackboard().run(raw)
        return result, {record.subscriber: record for record in result.trajectory}

    def test_each_subscriber_consumes_exactly_once_in_order(self):
        board = blackboard.build_default_blackboard()
        result = board.run("def f():\n    pass\n")
        self.assertEqual(
            tuple(record.subscriber for record in result.trajectory),
            board.subscribers,
        )
        self.assertEqual(
            [record.index for record in result.trajectory],
            list(range(len(board.subscribers))),
        )

    def test_trigger_events_reflect_explicit_subscriptions(self):
        result, records = self._records("def f():\n    pass\n")
        self.assertEqual(
            {name: records[name].event for name in records},
            {
                "parse_code": "raw",
                "classify_fragment": "normalized",
                "summarize_fragment": "fragment_kind",
                "suggest_tests": "summary",
                "validate_input": "fragment_kind",
            },
        )
        self.assertNotIn("error", result.event_log)

    def test_inputs_feed_from_prior_outputs(self):
        _, records = self._records("def f():\n    pass\n")

        self.assertEqual(
            records["classify_fragment"].inputs["normalized"],
            records["parse_code"].outputs["normalized"],
        )
        self.assertEqual(
            records["summarize_fragment"].inputs["fragment_kind"],
            records["classify_fragment"].outputs["fragment_kind"],
        )
        self.assertEqual(
            records["suggest_tests"].inputs["summary"],
            records["summarize_fragment"].outputs["summary"],
        )
        self.assertEqual(
            records["suggest_tests"].inputs["fragment_kind"],
            records["classify_fragment"].outputs["fragment_kind"],
        )
        self.assertEqual(
            records["validate_input"].inputs["fragment_kind"],
            records["classify_fragment"].outputs["fragment_kind"],
        )

    def test_outputs_match_declared_keys(self):
        _, records = self._records("def f():\n    pass\n")
        table = {action.name: action for action in fixtures.build_action_table()}
        for name, record in records.items():
            spec = table[name]
            self.assertEqual(set(record.outputs.keys()), set(spec.outputs))

    def test_validate_only_writes_error_on_failure(self):
        happy, happy_records = self._records("def f():\n    pass\n")
        self.assertIsNone(happy_records["validate_input"].outputs["error"])

        failed, failed_records = self._records("")
        self.assertIsNotNone(failed_records["validate_input"].outputs["error"])
        self.assertIn("error", failed.event_log)


class BlackboardDeterminismTests(unittest.TestCase):
    """验证运行结果确定、可序列化且状态相互隔离。"""

    def test_run_is_deterministic(self):
        raw = "class A:\n    pass\n"
        first = blackboard.build_default_blackboard().run(raw).as_dict()
        second = blackboard.build_default_blackboard().run(raw).as_dict()
        self.assertEqual(first, second)

    def test_serialization_is_json_friendly(self):
        result = blackboard.build_default_blackboard().run("def f():\n    pass\n")
        payload = json.dumps(result.as_dict(), sort_keys=True)
        self.assertIn("event_log", payload)
        self.assertIn("trajectory", payload)

    def test_fresh_board_isolation(self):
        first = blackboard.build_default_blackboard().run("def f():\n    pass\n")
        second = blackboard.build_default_blackboard().run("print(1)")
        self.assertTrue(first.ok)
        self.assertFalse(second.ok)
        self.assertEqual(first.final_state["fragment_kind"], "function")
        self.assertEqual(second.final_state["fragment_kind"], "unknown")

    def test_same_board_can_rerun_in_isolation(self):
        board = blackboard.build_default_blackboard()
        first = board.run("print(1)")
        second = board.run("def f():\n    pass\n")
        self.assertFalse(first.ok)
        self.assertTrue(second.ok)
        self.assertIn("error", first.final_state)
        # run 会重置共享状态，第一次的 error 不应残留到第二次的 happy path。
        self.assertNotIn("error", second.final_state)
        self.assertEqual(second.final_state["fragment_kind"], "function")


class BlackboardNoNetworkTests(unittest.TestCase):
    """验证构建与运行黑板不产生任何网络调用。"""

    def test_running_blackboard_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：blackboard 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            board = blackboard.build_default_blackboard()
            result = board.run("def f():\n    pass\n")
            self.assertTrue(result.ok)


if __name__ == "__main__":
    unittest.main()
