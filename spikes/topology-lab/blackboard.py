"""Blackboard 拓扑：共享状态 / 事件驱动的最小实现。

Blackboard 让每个假设动作成为共享状态的订阅者：动作向共享黑板写入状态，并订阅
其依赖键对应的事件；当依赖键全部就绪时，由事件触发消费。消费轨迹记录触发事件、
订阅者读取的输入与写入的输出。与 Pipeline 的顺序链不同，Blackboard 的依赖关系
通过显式订阅声明，执行顺序由事件触发而非固定连接顺序决定。

这里出现的动作名称、依赖与组合方式均为**可替换假设**，仅用于让三种拓扑拥有相同
输入输出以便比较，不构成 Specry 已确认的产品能力目录或生产边界。
本模块不访问网络、不调用 LLM 或付费 API，所有结果由内存对象确定生成。

重复事件与循环触发由 ``_fired`` 一次性守卫保证终止与确定性：每个订阅者在
一次运行中最多消费一次，事件日志仍保留重复触发，无人订阅的事件只记录不触发。
订阅者抛异常时被捕获并写入 ``error``、记录到失败片段，供与 Pipeline 的失败
行为对照——Pipeline 顺序短路下游，Blackboard 只隔离失败者、同级独立订阅者仍可运行。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Set, Tuple

from fixtures import MockState, build_action_table, fresh_state


@dataclass(frozen=True)
class Subscriber:
    """共享状态的订阅者：订阅的事件、声明的输出键与作用于状态的函数。"""

    name: str
    subscribes: Tuple[str, ...]
    outputs: Tuple[str, ...]
    fn: Callable[[MockState], None] = field(compare=False, repr=False)


@dataclass(frozen=True)
class ConsumptionRecord:
    """一次事件消费的轨迹片段：触发事件、订阅者及读取/写入的键值。"""

    index: int
    event: str
    subscriber: str
    inputs: Dict[str, object]
    outputs: Dict[str, object]

    def as_dict(self) -> Dict[str, object]:
        return {
            "index": self.index,
            "event": self.event,
            "subscriber": self.subscriber,
            "inputs": dict(self.inputs),
            "outputs": dict(self.outputs),
        }


@dataclass(frozen=True)
class FailureRecord:
    """订阅者执行抛异常时记录的失败片段，供与 Pipeline 的失败轨迹对照。"""

    index: int
    subscriber: str
    error: str

    def as_dict(self) -> Dict[str, object]:
        return {
            "index": self.index,
            "subscriber": self.subscriber,
            "error": self.error,
        }


@dataclass(frozen=True)
class BlackboardResult:
    """一次运行的最终结果：成功与否、错误信息、最终状态、消费轨迹、事件日志与失败片段。"""

    ok: bool
    error: str
    final_state: Dict[str, object]
    trajectory: Tuple[ConsumptionRecord, ...]
    event_log: Tuple[str, ...]
    failures: Tuple[FailureRecord, ...]

    def as_dict(self) -> Dict[str, object]:
        return {
            "ok": self.ok,
            "error": self.error,
            "final_state": dict(self.final_state),
            "event_log": list(self.event_log),
            "trajectory": [record.as_dict() for record in self.trajectory],
            "failures": [record.as_dict() for record in self.failures],
        }


class Blackboard:
    """共享状态 / 事件驱动黑板：订阅者写入共享状态并订阅事件触发消费。"""

    def __init__(self, state: Optional[MockState] = None) -> None:
        self._state = state if state is not None else fresh_state()
        self._subscribers: List[Subscriber] = []
        self._fired: Set[str] = set()
        self._event_log: List[str] = []
        self._trajectory: List[ConsumptionRecord] = []
        self._failures: List[FailureRecord] = []

    def subscribe(self, subscriber: Subscriber) -> "Blackboard":
        self._subscribers.append(subscriber)
        return self

    @property
    def subscribers(self) -> Tuple[str, ...]:
        return tuple(subscriber.name for subscriber in self._subscribers)

    def write(self, key: str, value: object) -> "Blackboard":
        """向共享状态写入一个键，并以该键为事件名发射事件。"""
        self._state.set(key, value)
        self.emit(key)
        return self

    def emit(self, event: str) -> "Blackboard":
        """消费一个事件：按订阅顺序触发所有监听该事件且依赖就绪的订阅者。"""
        self._event_log.append(event)
        for subscriber in list(self._subscribers):
            if event not in subscriber.subscribes:
                continue
            if subscriber.name in self._fired:
                continue
            if not self._inputs_ready(subscriber):
                continue
            self._fire(subscriber, event)
        return self

    def _inputs_ready(self, subscriber: Subscriber) -> bool:
        return all(self._state.has(key) for key in subscriber.subscribes)

    def _fire(self, subscriber: Subscriber, event: str) -> None:
        inputs = {key: self._state.get(key) for key in subscriber.subscribes}
        self._fired.add(subscriber.name)
        before = self._state.snapshot()
        try:
            subscriber.fn(self._state)
        except Exception as exc:  # 实验刻意捕获注入动作的失败，与 Pipeline 的异常捕获对齐
            self._failures.append(
                FailureRecord(
                    index=len(self._failures),
                    subscriber=subscriber.name,
                    error=str(exc),
                )
            )
            self._state.set("error", f"订阅者 {subscriber.name} 执行失败：{exc}")
            return
        after = self._state.snapshot()
        outputs = {key: self._state.get(key) for key in subscriber.outputs}
        self._trajectory.append(
            ConsumptionRecord(
                index=len(self._trajectory),
                event=event,
                subscriber=subscriber.name,
                inputs=inputs,
                outputs=outputs,
            )
        )
        # 订阅者写入后发生变化的键即成为新事件，驱动下游订阅者继续消费。
        for key in after:
            if key not in before or before[key] != after[key]:
                self.emit(key)

    def reset(self) -> "Blackboard":
        """清空共享状态与本次运行的轨迹，保留订阅关系。"""
        self._state.reset()
        self._fired.clear()
        self._event_log.clear()
        self._trajectory.clear()
        self._failures.clear()
        return self

    def result(self) -> BlackboardResult:
        error = self._state.get("error")
        return BlackboardResult(
            ok=error is None,
            error="" if error is None else str(error),
            final_state=self._state.snapshot(),
            trajectory=tuple(self._trajectory),
            event_log=tuple(self._event_log),
            failures=tuple(self._failures),
        )

    def run(self, raw: str) -> BlackboardResult:
        """以 raw 为唯一初始输入驱动订阅图，返回最终状态、消费轨迹与失败结果。

        每次 run 都会重置共享状态与轨迹（保留订阅关系），因此同一实例可重复运行
        且结果相互隔离、确定。
        """
        self.reset()
        self.write("raw", raw)
        return self.result()


# ---- 假设动作实现（可替换） ----


def _act_parse_code(state: MockState) -> None:
    state.set("normalized", str(state.get("raw", "")).strip())


def _act_classify_fragment(state: MockState) -> None:
    normalized = str(state.get("normalized", ""))
    if normalized.startswith("def "):
        kind = "function"
    elif normalized.startswith("class "):
        kind = "class"
    else:
        kind = "unknown"
    state.set("fragment_kind", kind)


def _act_summarize_fragment(state: MockState) -> None:
    kind = str(state.get("fragment_kind", "unknown"))
    normalized = str(state.get("normalized", ""))
    state.set("summary", f"{kind} 片段，共 {len(normalized)} 字符")


def _act_suggest_tests(state: MockState) -> None:
    kind = str(state.get("fragment_kind", "unknown"))
    state.set("tests", [] if kind == "unknown" else [f"test_{kind}_happy_path"])


def _act_validate_input(state: MockState) -> None:
    raw = str(state.get("raw", ""))
    kind = str(state.get("fragment_kind", "unknown"))
    if not raw.strip():
        state.set("error", "空输入：无法解析")
    elif kind == "unknown":
        state.set("error", "未知片段：无法生成建议")


_ACTION_FUNCTIONS: Dict[str, Callable[[MockState], None]] = {
    "parse_code": _act_parse_code,
    "classify_fragment": _act_classify_fragment,
    "summarize_fragment": _act_summarize_fragment,
    "suggest_tests": _act_suggest_tests,
    "validate_input": _act_validate_input,
}

# validate_input 除了动作表声明的 raw 之外，还依赖 classify_fragment 产出的
# fragment_kind 才能判定失败分支；Blackboard 把这一依赖显式化为订阅事件。
_EXTRA_SUBSCRIPTIONS: Dict[str, Tuple[str, ...]] = {
    "validate_input": ("fragment_kind",),
}


def build_default_blackboard() -> Blackboard:
    """按共享动作表构造默认黑板，动作的依赖通过订阅事件显式声明。"""
    board = Blackboard()
    for spec in build_action_table():
        subscribes = tuple(spec.inputs) + _EXTRA_SUBSCRIPTIONS.get(spec.name, ())
        board.subscribe(
            Subscriber(
                name=spec.name,
                subscribes=subscribes,
                outputs=spec.outputs,
                fn=_ACTION_FUNCTIONS[spec.name],
            )
        )
    return board
