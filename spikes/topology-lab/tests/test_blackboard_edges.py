"""blackboard.py 的边界与失败对照测试：重复事件、无人订阅、循环触发，以及与 Pipeline 失败表现的对照。

Blackboard 通过 ``_fired`` 一次性守卫保证每个订阅者每次运行至多消费一次：
重复事件只重复记录、不再重复触发；循环触发在守卫处收敛。无人订阅的事件仅
记录在事件日志中。订阅者抛异常被捕获并记录为失败，供与 Pipeline 的顺序短路
行为作可复核对照。

注入的 Mock 订阅者与真实实现一样是**可替换假设**，仅用于验证 Blackboard 机制。
"""

import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 blackboard / fixtures / pipeline。
_TOPOLOGY_LAB = Path(__file__).resolve().parents[1]
if str(_TOPOLOGY_LAB) not in sys.path:
    sys.path.insert(0, str(_TOPOLOGY_LAB))

import blackboard  # noqa: E402
import fixtures  # noqa: E402
import pipeline  # noqa: E402


def _raising_fn(message="注入的订阅者失败"):
    """返回一个在调用时抛异常的 Mock 订阅者函数。"""

    def _fn(state):
        raise RuntimeError(message)

    return _fn


class DuplicateEventTests(unittest.TestCase):
    """重复事件只重复记录，不重复触发已消费的订阅者。"""

    def test_duplicate_write_fires_subscriber_exactly_once(self):
        board = blackboard.Blackboard()
        calls = []

        def handler(state):
            calls.append(state.get("n"))
            state.set("total", len(calls))

        board.subscribe(blackboard.Subscriber("counter", ("n",), ("total",), handler))
        board.write("n", 1)
        board.write("n", 2)  # 重复事件：同一键再次写入

        result = board.result()
        self.assertEqual(calls, [1])  # fire-once 语义
        self.assertEqual(result.final_state["total"], 1)
        self.assertEqual(len(result.trajectory), 1)

    def test_duplicate_event_preserved_in_event_log(self):
        board = blackboard.Blackboard()
        board.subscribe(
            blackboard.Subscriber("keep", ("n",), ("total",), lambda s: s.set("total", 1))
        )
        board.write("n", 1)
        board.write("n", 2)

        self.assertEqual(board.result().event_log.count("n"), 2)

    def test_re_emitted_event_from_changed_key_does_not_refire(self):
        board = blackboard.Blackboard()
        calls = []

        def handler(state):
            calls.append(state.get("x"))
            state.set("y", state.get("x"))

        board.subscribe(blackboard.Subscriber("echo", ("x",), ("y",), handler))
        # 先写 x 触发 echo，再写 y（echo 的产出键）不应再次触发 echo。
        board.write("x", 1)
        board.write("y", 99)

        result = board.result()
        self.assertEqual(calls, [1])
        self.assertEqual(len(result.trajectory), 1)


class UnsubscribedEventTests(unittest.TestCase):
    """无人订阅的事件与状态项只记录、不触发，也不会崩溃。"""

    def test_emit_without_subscribers_is_logged_and_idle(self):
        board = blackboard.Blackboard()
        board.emit("ghost")

        result = board.result()
        self.assertEqual(result.event_log, ("ghost",))
        self.assertEqual(result.trajectory, ())
        self.assertTrue(result.ok)

    def test_state_item_without_consumer_stays_dangling(self):
        board = blackboard.Blackboard()
        board.write("orphan", 42)

        result = board.result()
        self.assertIn("orphan", result.final_state)
        self.assertEqual(result.trajectory, ())
        self.assertIn("orphan", result.event_log)
        self.assertTrue(result.ok)


class CyclicTriggerTests(unittest.TestCase):
    """循环触发由 fire-once 守卫收敛：每个订阅者至多消费一次并确定终止。"""

    def test_two_way_cycle_terminates_with_each_subscriber_once(self):
        board = blackboard.Blackboard()

        def ping(state):
            state.set("y", state.get("x"))

        def pong(state):
            state.set("x", state.get("y") + 1)

        board.subscribe(blackboard.Subscriber("ping", ("x",), ("y",), ping))
        board.subscribe(blackboard.Subscriber("pong", ("y",), ("x",), pong))
        board.write("x", 1)

        result = board.result()
        self.assertEqual(sorted(r.subscriber for r in result.trajectory), ["ping", "pong"])
        self.assertEqual(len(result.trajectory), 2)
        # 初始 x + 由 pong 触发的第二次 x，随后守卫终止。
        self.assertEqual(result.event_log, ("x", "y", "x"))

    def test_self_loop_fires_once_and_stops(self):
        board = blackboard.Blackboard()

        def inc(state):
            state.set("n", state.get("n") + 1)

        board.subscribe(blackboard.Subscriber("inc", ("n",), ("n",), inc))
        board.write("n", 0)

        result = board.result()
        self.assertEqual(result.final_state["n"], 1)  # 只自增一次
        self.assertEqual(len(result.trajectory), 1)
        self.assertEqual(result.event_log.count("n"), 2)  # 初始 + 自触发一次

    def test_cycle_is_deterministic_across_runs(self):
        first = blackboard.Blackboard()

        def ping(state):
            state.set("y", state.get("x"))

        def pong(state):
            state.set("x", state.get("y") + 1)

        first.subscribe(blackboard.Subscriber("ping", ("x",), ("y",), ping))
        first.subscribe(blackboard.Subscriber("pong", ("y",), ("x",), pong))

        second = blackboard.Blackboard()
        second.subscribe(blackboard.Subscriber("ping", ("x",), ("y",), ping))
        second.subscribe(blackboard.Subscriber("pong", ("y",), ("x",), pong))

        self.assertEqual(first.write("x", 1).result().as_dict(), second.write("x", 1).result().as_dict())


class SubscriberFailureTests(unittest.TestCase):
    """订阅者抛异常被捕获并记录，而不是让整个运行崩溃。"""

    def test_failing_subscriber_records_error_without_raising(self):
        board = blackboard.Blackboard()
        board.subscribe(blackboard.Subscriber("boom", ("a",), ("b",), _raising_fn("boom 失败")))

        result = board.write("a", 1).result()
        self.assertFalse(result.ok)
        self.assertIn("boom", result.error)
        self.assertIn("boom 失败", result.error)
        self.assertEqual(len(result.failures), 1)
        self.assertEqual(result.failures[0].subscriber, "boom")
        self.assertEqual(result.failures[0].error, "boom 失败")
        self.assertEqual(result.trajectory, ())

    def test_failure_blocks_downstream_via_missing_input(self):
        board = blackboard.Blackboard()

        def after(state):
            state.set("c", state.get("b") * 2)

        board.subscribe(blackboard.Subscriber("boom", ("a",), ("b",), _raising_fn("boom")))
        board.subscribe(blackboard.Subscriber("after", ("b",), ("c",), after))

        result = board.write("a", 1).result()
        self.assertFalse(result.ok)
        self.assertNotIn("b", result.final_state)
        self.assertNotIn("c", result.final_state)
        self.assertEqual(result.trajectory, ())

    def test_independent_subscriber_survives_sibling_failure(self):
        board = blackboard.Blackboard()

        def independent(state):
            state.set("d", state.get("a") * 2)

        board.subscribe(blackboard.Subscriber("boom", ("a",), ("b",), _raising_fn("boom")))
        board.subscribe(blackboard.Subscriber("independent", ("a",), ("d",), independent))

        result = board.write("a", 3).result()
        self.assertFalse(result.ok)  # 仍有失败
        self.assertEqual(result.final_state["d"], 6)  # 独立订阅者照常运行
        self.assertEqual([r.subscriber for r in result.trajectory], ["independent"])


class PipelineBlackboardFailureComparisonTests(unittest.TestCase):
    """与 Pipeline 失败表现的可复核对照：顺序短路 vs 事件隔离。"""

    def test_pipeline_short_circuits_while_blackboard_isolates(self):
        # Pipeline：第二个阶段抛异常，第三个阶段绝不运行，轨迹为失败前缀。
        downstream = mock.Mock(return_value=None)
        pipe = pipeline.Pipeline(
            (
                pipeline.Stage("s1", ("raw",), ("a",), lambda s: s.set("a", 1)),
                pipeline.Stage("s2", ("a",), ("b",), _raising_fn("boom")),
                pipeline.Stage("s3", ("b",), ("c",), downstream),
            )
        )
        pipe_result = pipe.run(fixtures.fresh_state(), "x")
        self.assertFalse(pipe_result.ok)
        self.assertIn("s2", pipe_result.error)
        downstream.assert_not_called()
        self.assertEqual(tuple(t.name for t in pipe_result.trajectory), ("s1",))

        # Blackboard：失败订阅者的同级独立订阅者照常运行，只有失败者被隔离。
        board = blackboard.Blackboard()

        def sibling(state):
            state.set("d", 1)

        board.subscribe(blackboard.Subscriber("boom", ("a",), ("b",), _raising_fn("boom")))
        board.subscribe(blackboard.Subscriber("sibling", ("a",), ("d",), sibling))

        board_result = board.write("a", 1).result()
        self.assertFalse(board_result.ok)
        self.assertEqual(board_result.final_state["d"], 1)
        self.assertEqual([r.subscriber for r in board_result.trajectory], ["sibling"])
        self.assertEqual([f.subscriber for f in board_result.failures], ["boom"])

    def test_both_record_readable_error(self):
        pipe = pipeline.Pipeline(
            (
                pipeline.Stage("s1", ("raw",), ("a",), lambda s: s.set("a", 1)),
                pipeline.Stage("s2", ("a",), ("b",), _raising_fn("boom")),
            )
        )
        pipe_result = pipe.run(fixtures.fresh_state(), "x")

        board = blackboard.Blackboard()
        board.subscribe(blackboard.Subscriber("boom", ("a",), ("b",), _raising_fn("boom")))
        board_result = board.write("a", 1).result()

        self.assertIn("boom", pipe_result.error)
        self.assertIn("boom", board_result.error)
        self.assertIn("error", pipe_result.final_state)
        self.assertIn("error", board_result.final_state)


class EdgeNoNetworkTests(unittest.TestCase):
    """边界与失败路径同样不产生网络调用。"""

    def test_edges_and_failure_do_not_touch_network(self):
        def _no_socket(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：blackboard 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_no_socket):
            board = blackboard.Blackboard()

            def ping(state):
                state.set("y", state.get("x"))

            def pong(state):
                state.set("x", state.get("y") + 1)

            board.subscribe(blackboard.Subscriber("ping", ("x",), ("y",), ping))
            board.subscribe(blackboard.Subscriber("pong", ("y",), ("x",), pong))
            board.write("x", 1)

            failing = blackboard.Blackboard()
            failing.subscribe(blackboard.Subscriber("boom", ("a",), ("b",), _raising_fn("boom")))
            failing_result = failing.write("a", 1).result()

        self.assertFalse(failing_result.ok)


if __name__ == "__main__":
    unittest.main()
