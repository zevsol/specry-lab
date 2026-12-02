"""Pipeline 拓扑：顺序数据管道的最小实现。

Pipeline 把一组假设动作按固定顺序连接成链：前一动作写入状态的输出成为后一
动作的输入，执行轨迹记录每个阶段消费与产出的键值，并显式记录链的连接顺序。
任一阶段失败（抛异常或向状态写入 ``error``）会短路：停止后续阶段，保留已
完成阶段的轨迹，便于与 happy path 轨迹对照。

这里出现的动作名称、顺序与组合方式均为**可替换假设**，仅用于让三种拓扑拥有
相同输入输出以便比较，不构成 Specry 已确认的产品能力目录或生产边界。
本模块不访问网络、不调用 LLM 或付费 API，所有结果由内存对象确定生成。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Tuple

from fixtures import MockState, build_action_table, fresh_state


@dataclass(frozen=True)
class Stage:
    """管道中的一个阶段：名称、声明的输入/输出键与作用于状态的函数。"""

    name: str
    inputs: Tuple[str, ...]
    outputs: Tuple[str, ...]
    fn: Callable[[MockState], None] = field(compare=False, repr=False)


@dataclass(frozen=True)
class StageTrace:
    """单个阶段执行后的轨迹片段，记录该阶段消费与产出的键值。"""

    index: int
    name: str
    inputs: Dict[str, object]
    outputs: Dict[str, object]

    def as_dict(self) -> Dict[str, object]:
        return {
            "index": self.index,
            "name": self.name,
            "inputs": dict(self.inputs),
            "outputs": dict(self.outputs),
        }


@dataclass(frozen=True)
class PipelineResult:
    """一次运行的最终结果：成功与否、错误信息、最终状态与阶段轨迹。"""

    ok: bool
    error: str
    final_state: Dict[str, object]
    trajectory: Tuple[StageTrace, ...]
    connection_order: Tuple[str, ...]

    def as_dict(self) -> Dict[str, object]:
        return {
            "ok": self.ok,
            "error": self.error,
            "final_state": dict(self.final_state),
            "connection_order": list(self.connection_order),
            "trajectory": [trace.as_dict() for trace in self.trajectory],
        }


class Pipeline:
    """顺序管道：按固定连接顺序把状态依次传给每个阶段。"""

    def __init__(self, stages: Tuple[Stage, ...] = ()) -> None:
        self._stages: List[Stage] = list(stages)

    def add_stage(self, stage: Stage) -> "Pipeline":
        self._stages.append(stage)
        return self

    def replace_stage(self, name: str, stage: Stage) -> "Pipeline":
        """按名称替换一个已连接阶段，保留其余阶段及其顺序不变。"""
        for index, existing in enumerate(self._stages):
            if existing.name == name:
                self._stages[index] = stage
                return self
        raise KeyError(f"阶段不存在：{name}")

    @property
    def connection_order(self) -> Tuple[str, ...]:
        return tuple(stage.name for stage in self._stages)

    def run(self, state: MockState, raw: str) -> PipelineResult:
        """把 raw 写入状态，按连接顺序执行每个阶段并记录轨迹。

        任一阶段抛异常或写入 ``error`` 即短路：停止后续阶段，保留已完成阶段
        的轨迹，并把失败原因写回状态，便于与 happy path 轨迹对照。
        """
        state.set("raw", raw)
        trajectory: List[StageTrace] = []
        for index, stage in enumerate(self._stages):
            inputs = {key: state.get(key) for key in stage.inputs}
            try:
                stage.fn(state)
            except Exception as exc:  # 实验刻意捕获任意注入动作的失败
                state.set("error", f"阶段 {stage.name} 执行失败：{exc}")
                break
            outputs = {key: state.get(key) for key in stage.outputs}
            trajectory.append(
                StageTrace(index=index, name=stage.name, inputs=inputs, outputs=outputs)
            )
            if state.get("error") is not None:
                break
        error = state.get("error")
        return PipelineResult(
            ok=error is None,
            error="" if error is None else str(error),
            final_state=state.snapshot(),
            trajectory=tuple(trajectory),
            connection_order=self.connection_order,
        )

    def run_on_fresh(self, raw: str) -> PipelineResult:
        """在全新隔离状态上运行一次，便于横向对照与测试。"""
        return self.run(fresh_state(), raw)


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
    # 除声明的 raw 外还读取 classify_fragment 产出的 fragment_kind，
    # 以便把“未知片段”也判定为失败分支。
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


def build_default_pipeline() -> Pipeline:
    """按共享动作表的顺序构造默认管道，动作实现为可替换假设。"""
    stages = tuple(
        Stage(
            name=spec.name,
            inputs=spec.inputs,
            outputs=spec.outputs,
            fn=_ACTION_FUNCTIONS[spec.name],
        )
        for spec in build_action_table()
    )
    return Pipeline(stages)
