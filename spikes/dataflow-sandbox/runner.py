"""数据流对照 runner：用同一份共同 Mock 事实与一次变更事件运行三种事实源。

三种事实源（JSON 图谱 / Markdown 混合 / 对话流增量）消费完全相同的 fixture 与同一
``ChangeEvent``，只在事实源形态与传播机制上不同。本模块把每种方案的一次变更运行
统一成可横向对照的归一化字段：

- ``change_trace``：``apply_change`` 返回的操作轨迹（写了什么、改了什么）；
- ``explicit_edit_count``：变更轨迹中报告的显式编辑/确认对象数（三种方案口径一致：
  过期/待处理标记数 + 未知引用数，各计 1，事实字段本身由变更直接写入、不重复计入）；
- ``propagation``：归一化的传播结果——json 自动把受影响同步标记置为 ``stale``，
  markdown / 对话流只报告 ``manual_edits_required``，不自动传播；
- ``state_view``：变更后由事实源投影出的派生视图；
- ``drift_before_maintenance`` / ``drift_after_maintenance``：漂移探针在人工维护前后的
  可见结果；
- ``maintenance_actions`` / ``maintenance_action_count``：为消除漂移而额外执行的人工
  维护动作——json 因已自动传播而无需额外动作，markdown 需 ``update_marker_status``，
  对话流需 ``record_marker_status``。

计数只表示本实验中的显式修改步骤，不外推日常工作量；探针只检查被记录的关系，不解析
也不运行真实代码。本模块不访问网络、不调用 LLM 或付费 API，所有可观测内容使用内存
对象与固定顺序，重复运行得到完全相同的结果。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import conversation_log as conversation_mod
import fixture
import json_graph as json_mod
import markdown_hybrid as markdown_mod

# 三种事实源的固定对照顺序，保证汇总输出确定。
PARADIGM_NAMES = ("json_graph", "markdown_hybrid", "conversation_log")

# 漂移消除后应写入实现标记的状态：把「仍 synced 却被变更影响」的标记改为过期。
_RESOLVED_STATUS = fixture.STATUS_STALE


def _normalized_propagation(paradigm: str, trace: Dict[str, Any]) -> Dict[str, Any]:
    """把三种方案各自的传播轨迹归一化，供横向对照。

    json 自动传播（``propagated``），markdown / 对话流只报告 ``manual_edits_required``
    不自动传播。归一化字段统一为 ``mode`` / ``propagated`` / ``manual_edits_required``。
    """
    if paradigm == "json_graph":
        return {
            "mode": "automatic",
            "propagated": list(trace.get("propagated", [])),
            "manual_edits_required": [],
        }
    return {
        "mode": "manual",
        "propagated": [],
        "manual_edits_required": list(trace.get("manual_edits_required", [])),
    }


def _run_maintenance(
    paradigm: str, instance: Any, trace: Dict[str, Any]
) -> Tuple[Dict[str, Any], ...]:
    """对一次变更执行消除漂移所需的人工维护动作，返回动作轨迹元组。

    json 已自动把受影响同步标记置为 ``stale``，无需额外动作；markdown 通过
    ``update_marker_status``、对话流通过 ``record_marker_status`` 逐条人工修正。动作
    只针对轨迹中报告的 ``manual_edits_required`` 标记，缺失引用（missing_relations）
    不在本实验里补全，仅被保留为可见的待确认项。
    """
    actions: List[Dict[str, Any]] = []
    if paradigm == "json_graph":
        return tuple(actions)

    if paradigm == "markdown_hybrid":
        for marker_id in trace.get("manual_edits_required", []):
            actions.append(instance.update_marker_status(marker_id, _RESOLVED_STATUS))
        return tuple(actions)

    if paradigm == "conversation_log":
        for marker_id in trace.get("manual_edits_required", []):
            actions.append(instance.record_marker_status(marker_id, _RESOLVED_STATUS))
        return tuple(actions)

    raise ValueError(f"未知事实源：{paradigm}")


def _build_instance(paradigm: str, bundle: Dict[str, Any]) -> Any:
    """由共同 fixture bundle 构造某方案的事实源实例。"""
    if paradigm == "json_graph":
        return json_mod.JsonGraph(json_mod.build_graph(bundle))
    if paradigm == "markdown_hybrid":
        return markdown_mod.MarkdownHybrid(markdown_mod.render(bundle))
    if paradigm == "conversation_log":
        return conversation_mod.ConversationLog(conversation_mod.build_log(bundle))
    raise ValueError(f"未知事实源：{paradigm}")


@dataclass(frozen=True)
class ParadigmOutcome:
    """单一事实源在一次变更上的运行结果，统一成可横向对照的归一化字段。"""

    paradigm: str
    change_trace: Dict[str, Any]
    propagation: Dict[str, Any]
    state_view: List[Dict[str, Any]]
    drift_before_maintenance: Dict[str, Any]
    maintenance_actions: Tuple[Dict[str, Any], ...]
    drift_after_maintenance: Dict[str, Any]

    @property
    def explicit_edit_count(self) -> int:
        """变更轨迹报告的显式编辑/确认对象数（三种方案口径一致）。"""
        return int(self.change_trace.get("explicit_edit_count", 0))

    @property
    def maintenance_action_count(self) -> int:
        """为消除漂移而额外执行的人工维护动作数。"""
        return len(self.maintenance_actions)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "paradigm": self.paradigm,
            "change_trace": dict(self.change_trace),
            "explicit_edit_count": self.explicit_edit_count,
            "propagation": dict(self.propagation),
            "state_view": [dict(item) for item in self.state_view],
            "drift_before_maintenance": dict(self.drift_before_maintenance),
            "maintenance_actions": [dict(action) for action in self.maintenance_actions],
            "maintenance_action_count": self.maintenance_action_count,
            "drift_after_maintenance": dict(self.drift_after_maintenance),
        }


@dataclass(frozen=True)
class ComparisonReport:
    """一份完整数据流对照报告：fixture 版本标签与三种方案的逐项结果。"""

    fixture_version: str
    paradigms: Tuple[ParadigmOutcome, ...]

    def outcome(self, paradigm: str) -> ParadigmOutcome:
        for outcome in self.paradigms:
            if outcome.paradigm == paradigm:
                return outcome
        raise KeyError(f"未知事实源：{paradigm}")

    def explicit_edit_counts(self) -> Dict[str, int]:
        return {outcome.paradigm: outcome.explicit_edit_count for outcome in self.paradigms}

    def maintenance_action_counts(self) -> Dict[str, int]:
        return {
            outcome.paradigm: outcome.maintenance_action_count for outcome in self.paradigms
        }

    def as_dict(self) -> Dict[str, Any]:
        return {
            "fixture_version": self.fixture_version,
            "paradigms": [outcome.as_dict() for outcome in self.paradigms],
        }


class Runner:
    """持有共同 fixture 与一次变更事件，逐个运行三种事实源并汇总对照结果。"""

    def __init__(
        self,
        bundle: Optional[Dict[str, Any]] = None,
        change_event: Optional[Any] = None,
    ) -> None:
        self.bundle = bundle if bundle is not None else fixture.build_fixture_bundle()
        self.change_event = (
            change_event if change_event is not None else fixture.build_change_events()[0]
        )

    def run_paradigm(self, paradigm: str) -> ParadigmOutcome:
        """在共同变更上运行一种事实源，产出归一化的对照结果。"""
        instance = _build_instance(paradigm, self.bundle)

        trace = instance.apply_change(self.change_event)
        propagation = _normalized_propagation(paradigm, trace)
        state_view = instance.state_view()
        drift_before = instance.inspect_state()

        maintenance_actions = _run_maintenance(paradigm, instance, trace)
        drift_after = instance.inspect_state()

        return ParadigmOutcome(
            paradigm=paradigm,
            change_trace=trace,
            propagation=propagation,
            state_view=state_view,
            drift_before_maintenance=drift_before,
            maintenance_actions=maintenance_actions,
            drift_after_maintenance=drift_after,
        )

    def compare(self) -> ComparisonReport:
        """用共同 fixture 与变更事件运行三种事实源，返回完整对照报告。"""
        outcomes = tuple(self.run_paradigm(name) for name in PARADIGM_NAMES)
        return ComparisonReport(
            fixture_version=fixture.FIXTURE_VERSION, paradigms=outcomes
        )


def run_comparison(
    bundle: Optional[Dict[str, Any]] = None,
    change_event: Optional[Any] = None,
) -> ComparisonReport:
    """使用默认 fixture 与变更事件运行三种事实源，返回对照报告（纯内存、可序列化）。"""
    return Runner(bundle=bundle, change_event=change_event).compare()
