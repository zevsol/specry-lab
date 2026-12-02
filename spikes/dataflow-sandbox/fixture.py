"""数据流实验的共同 Mock 输入：需求事实、实现状态、修改事件与一条冲突记录。

这里出现的实体数量、字段名与"同步/过期/缺失"标记全部是**可替换假设**，仅用于让
三种事实源（JSON 图谱 / Markdown 混合 / 对话流增量）拥有相同输入输出以便比较，
**不构成** Specry 已确认的事实源形态、文档清单或目录规范。禁止从本模块的命名与
规模推导生产实体数量。

本模块不访问网络、不调用 LLM 或付费 API：所有数据都在内存中确定性构造，没有
I/O、随机数或时间依赖；序列化固定键顺序，因此重复序列化得到完全相同的字节。
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Dict, Tuple

# 版本标签：用于把这份基线固定下来，保证不同适配器与测试消费的是同一版本输入。
FIXTURE_VERSION = "fixture-2026.12.02"

# 实现状态词汇：同步 / 过期 / 缺失。仅为本实验的状态标签，不是生产状态机。
STATUS_SYNCED = "synced"
STATUS_STALE = "stale"
STATUS_MISSING = "missing"

# 冲突处理取值：待确认。冲突时不默默覆盖不同来源的信息。
RESOLUTION_NEEDS_CONFIRMATION = "needs_confirmation"


@dataclass(frozen=True)
class RequirementFact:
    """一条需求事实，附带验收标准与版本标签，作为三种事实源的共同输入。"""

    id: str
    title: str
    description: str
    acceptance_criteria: Tuple[str, ...]
    version: str = FIXTURE_VERSION

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "acceptance_criteria": list(self.acceptance_criteria),
            "version": self.version,
        }


@dataclass(frozen=True)
class ImplementationMarker:
    """一条关联实现标记，用 status 表示同步 / 过期 / 缺失。

    标记只携带实验 ID 与状态，不解析也不运行真实代码；requirement_id 指向需求
    事实，构成变更影响传播可检查的显式关联。
    """

    id: str
    requirement_id: str
    status: str
    note: str = ""

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "requirement_id": self.requirement_id,
            "status": self.status,
            "note": self.note,
        }


@dataclass(frozen=True)
class ChangeEvent:
    """一条修改事件：修改需求事实的某个字段，并携带与实现标记的显式关系。

    field/old_value/new_value 只描述"改了什么"，related_marker_ids 描述"这次修改
    与哪些实现标记相关"，是漂移探针检查的显式关联入口。
    """

    id: str
    requirement_id: str
    field: str
    old_value: str
    new_value: str
    related_marker_ids: Tuple[str, ...]

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "requirement_id": self.requirement_id,
            "field": self.field,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "related_marker_ids": list(self.related_marker_ids),
        }


@dataclass(frozen=True)
class ConflictRecord:
    """一条冲突记录：两个来源对同一需求给出不一致信息，标记为待确认。

    冲突不默默覆盖：resolution 固定为待确认，供后续人工判断；source_a/source_b
    是描述不同信息来源的标签。
    """

    id: str
    requirement_id: str
    source_a: str
    source_b: str
    summary: str
    resolution: str = RESOLUTION_NEEDS_CONFIRMATION

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "requirement_id": self.requirement_id,
            "source_a": self.source_a,
            "source_b": self.source_b,
            "summary": self.summary,
            "resolution": self.resolution,
        }


def build_requirement_facts() -> Tuple[RequirementFact, ...]:
    """返回需求事实，顺序固定，供三种事实源消费相同输入。"""
    return (
        RequirementFact(
            id="REQ-001",
            title="事实来源可追溯",
            description="系统应记录每条需求事实的来源与更新时间，使后续变更能追溯到写入来源。",
            acceptance_criteria=(
                "每条事实都带有来源标签",
                "重复写入同一事实不产生重复条目",
            ),
        ),
        RequirementFact(
            id="REQ-002",
            title="事实源可重复序列化",
            description="事实源内容应以固定顺序序列化为文本，供比对、审计与跨方案对照。",
            acceptance_criteria=(
                "相同输入两次序列化得到相同字节",
                "序列化结果可解析回等价结构",
            ),
        ),
        RequirementFact(
            id="REQ-003",
            title="变更影响传播",
            description="修改一条需求事实后，应能找到受影响的实现标记并提示是否过期。",
            acceptance_criteria=(
                "修改事实能关联到相关实现标记",
                "过期标记不会被静默覆盖",
            ),
        ),
    )


def build_implementation_markers() -> Tuple[ImplementationMarker, ...]:
    """返回关联实现标记，顺序固定。

    刻意注入一处不一致：CHG-001 修改了 REQ-002 的验收标准，但 IMPL-002 未随事实
    更新，仍标记为 synced（实际已过期），用于观察三种事实源如何暴露这一脱节。
    """
    return (
        ImplementationMarker(
            id="IMPL-001",
            requirement_id="REQ-001",
            status=STATUS_SYNCED,
        ),
        ImplementationMarker(
            id="IMPL-002",
            requirement_id="REQ-002",
            status=STATUS_SYNCED,
            note="CHG-001 已修改验收标准，但本标记未更新，实际已过期（刻意不一致）",
        ),
        ImplementationMarker(
            id="IMPL-003",
            requirement_id="REQ-003",
            status=STATUS_MISSING,
            note="尚无实现",
        ),
    )


def build_change_events() -> Tuple[ChangeEvent, ...]:
    """返回一项修改事件：改动 REQ-002 的验收标准，并携带与 IMPL-002 的显式关系。"""
    return (
        ChangeEvent(
            id="CHG-001",
            requirement_id="REQ-002",
            field="acceptance_criteria",
            old_value="相同输入两次序列化得到相同字节",
            new_value="相同输入两次序列化得到相同字节；结果可解析回等价结构",
            related_marker_ids=("IMPL-002",),
        ),
    )


def build_conflicts() -> Tuple[ConflictRecord, ...]:
    """返回一条冲突记录：两个来源对 REQ-002 的状态说法不一致，标记为待确认。"""
    return (
        ConflictRecord(
            id="CONFLICT-001",
            requirement_id="REQ-002",
            source_a="实现标记",
            source_b="修改事件",
            summary="实现标记 IMPL-002 仍为 synced，但修改事件 CHG-001 显示 REQ-002 "
            "验收标准已修改，标记与事实脱节。",
        ),
    )


def build_fixture_bundle() -> Dict[str, object]:
    """一次性构造需求事实、实现标记、修改事件与冲突记录，便于汇总调用。"""
    return {
        "version": FIXTURE_VERSION,
        "requirement_facts": build_requirement_facts(),
        "implementation_markers": build_implementation_markers(),
        "change_events": build_change_events(),
        "conflicts": build_conflicts(),
    }


def serialize() -> str:
    """把完整 fixture 序列化为稳定字符串，重复调用得到相同字节。"""
    payload = {
        "version": FIXTURE_VERSION,
        "requirement_facts": [fact.as_dict() for fact in build_requirement_facts()],
        "implementation_markers": [
            marker.as_dict() for marker in build_implementation_markers()
        ],
        "change_events": [event.as_dict() for event in build_change_events()],
        "conflicts": [conflict.as_dict() for conflict in build_conflicts()],
    }
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)
