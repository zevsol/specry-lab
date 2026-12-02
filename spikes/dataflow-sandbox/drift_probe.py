"""代码脱节探针：只依据显式 Mock 关联发现过期、缺失与不一致标记。

本探针**只检查被登记的关联**——实现标记的 ``requirement_id``/``status`` 与变更事件的
``related_marker_ids``——不解析、不运行真实代码，也不从 ``implements`` 之类的间接关系
反推「某个标记应该过期」。因此它能发现的三类问题是：

- **过期（stale）**：标记状态为 ``stale``，即人已确认其落后于事实；
- **缺失（missing）**：标记状态为 ``missing``（尚无实现），或某条关联引用了输入中
  不存在的需求 / 标记 id；
- **不一致（drifted）**：标记仍为 ``synced``，却被某条变更事件在
  ``related_marker_ids`` 中显式登记为受影响——登记了却没同步，标记与事实脱节。

关键边界（由 ``tests/test_drift_probe.py`` 显式证明）：变更事件**未登记**某标记为受
影响时，即使该标记通过 ``requirement_id`` 指向同一需求而与本次变更间接相关，探针也
**无法推断**其脱节——它只相信变更事件里显式登记的关系。这一局限意味着：探针能发现
的是「已记录关系中的可见性」，真实仓库里未登记的依赖仍需另行验证，不能由玩具探针
推断。

本模块不访问网络、不调用 LLM 或付费 API；对同一输入，输出顺序固定、结果确定。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import fixture

STATUS_SYNCED = fixture.STATUS_SYNCED
STATUS_STALE = fixture.STATUS_STALE
STATUS_MISSING = fixture.STATUS_MISSING
RESOLUTION_NEEDS_CONFIRMATION = fixture.RESOLUTION_NEEDS_CONFIRMATION


@dataclass(frozen=True)
class Marker:
    """实现标记的显式关联：指向需求（requirement_id）+ 状态（status）。"""

    id: str
    requirement_id: str
    status: str
    note: str = ""


@dataclass(frozen=True)
class Change:
    """变更事件携带的显式关系：改了哪条需求、与哪些实现标记相关。

    只保留探针需要的字段；field/old_value/new_value 与脱节判定无关。
    """

    id: str
    requirement_id: str
    related_marker_ids: Tuple[str, ...] = ()


@dataclass(frozen=True)
class Conflict:
    """冲突记录：两个来源对同一需求说法不一致，resolution 标记待确认。"""

    id: str
    requirement_id: str
    source_a: str = ""
    source_b: str = ""
    summary: str = ""
    resolution: str = RESOLUTION_NEEDS_CONFIRMATION


@dataclass(frozen=True)
class ProbeInput:
    """探针的规范化输入：只包含显式关联，不含任何真实代码或运行时状态。"""

    requirements: Tuple[str, ...]
    markers: Tuple[Marker, ...] = ()
    changes: Tuple[Change, ...] = ()
    conflicts: Tuple[Conflict, ...] = ()


def _coerce_marker(value: Any) -> Marker:
    """接受 Marker、带 as_dict 的对象或 dict，返回 Marker。"""
    if isinstance(value, Marker):
        return value
    if hasattr(value, "as_dict"):
        value = value.as_dict()
    if isinstance(value, dict):
        return Marker(
            id=value["id"],
            requirement_id=value["requirement_id"],
            status=value["status"],
            note=value.get("note", ""),
        )
    raise TypeError("marker 必须是 Marker、带 as_dict 的对象或 dict")


def _coerce_change(value: Any) -> Change:
    """接受 Change、带 as_dict 的对象或 dict，返回 Change。"""
    if isinstance(value, Change):
        return value
    if hasattr(value, "as_dict"):
        value = value.as_dict()
    if isinstance(value, dict):
        return Change(
            id=value["id"],
            requirement_id=value["requirement_id"],
            related_marker_ids=tuple(value.get("related_marker_ids", [])),
        )
    raise TypeError("change 必须是 Change、带 as_dict 的对象或 dict")


def _coerce_conflict(value: Any) -> Conflict:
    """接受 Conflict、带 as_dict 的对象或 dict，返回 Conflict。"""
    if isinstance(value, Conflict):
        return value
    if hasattr(value, "as_dict"):
        value = value.as_dict()
    if isinstance(value, dict):
        return Conflict(
            id=value["id"],
            requirement_id=value["requirement_id"],
            source_a=value.get("source_a", ""),
            source_b=value.get("source_b", ""),
            summary=value.get("summary", ""),
            resolution=value.get("resolution", RESOLUTION_NEEDS_CONFIRMATION),
        )
    raise TypeError("conflict 必须是 Conflict、带 as_dict 的对象或 dict")


def make_input(
    requirements,
    markers=(),
    changes=(),
    conflicts=(),
) -> ProbeInput:
    """由普通数据构造探针输入；显式关联只来自 markers/changes 的登记字段。"""
    return ProbeInput(
        requirements=tuple(requirements),
        markers=tuple(_coerce_marker(m) for m in markers),
        changes=tuple(_coerce_change(c) for c in changes),
        conflicts=tuple(_coerce_conflict(c) for c in conflicts),
    )


def from_bundle(bundle: Optional[Dict[str, Any]] = None) -> ProbeInput:
    """由共同 fixture bundle 构造探针输入（只取显式关联字段，不解析真实代码）。"""
    if bundle is None:
        bundle = fixture.build_fixture_bundle()
    return ProbeInput(
        requirements=tuple(fact.id for fact in bundle["requirement_facts"]),
        markers=tuple(
            Marker(m.id, m.requirement_id, m.status, m.note)
            for m in bundle["implementation_markers"]
        ),
        changes=tuple(
            Change(e.id, e.requirement_id, tuple(e.related_marker_ids))
            for e in bundle["change_events"]
        ),
        conflicts=tuple(
            Conflict(c.id, c.requirement_id, c.source_a, c.source_b, c.summary, c.resolution)
            for c in bundle["conflicts"]
        ),
    )


def probe(source: ProbeInput) -> Dict[str, Any]:
    """对显式关联运行漂移探针，返回过期 / 缺失 / 不一致标记与缺失关系。

    返回字段：
    - ``requirements``：需求 id 排序列表；
    - ``drifted_markers``：仍为 ``synced`` 却被变更事件显式登记为受影响的标记（不一致）；
    - ``stale_markers`` / ``missing_markers``：状态为 stale / missing 的标记；
    - ``conflicts``：resolution 为待确认的冲突记录；
    - ``missing_relations``：关联引用但输入中不存在的需求 / 标记 id。

    探针只沿 ``change.related_marker_ids`` 这一条显式关联做脱节判定，不做任何反向推断。
    """
    req_ids = set(source.requirements)
    marker_by_id = {m.id: m for m in source.markers}

    missing: set = set()
    drifted: List[str] = []
    drifted_seen: set = set()

    for marker in source.markers:
        if marker.requirement_id not in req_ids:
            missing.add(marker.requirement_id)

    for change in source.changes:
        if change.requirement_id not in req_ids:
            missing.add(change.requirement_id)
            continue
        for marker_id in change.related_marker_ids:
            marker = marker_by_id.get(marker_id)
            if marker is None:
                missing.add(marker_id)
            elif marker.status == STATUS_SYNCED and marker_id not in drifted_seen:
                drifted.append(marker_id)
                drifted_seen.add(marker_id)

    for conflict in source.conflicts:
        if conflict.requirement_id not in req_ids:
            missing.add(conflict.requirement_id)

    stale_markers = sorted(m.id for m in source.markers if m.status == STATUS_STALE)
    missing_markers = sorted(m.id for m in source.markers if m.status == STATUS_MISSING)
    conflicts_needing = [
        {
            "id": c.id,
            "requirement_id": c.requirement_id,
            "source_a": c.source_a,
            "source_b": c.source_b,
            "summary": c.summary,
            "resolution": c.resolution,
        }
        for c in source.conflicts
        if c.resolution == RESOLUTION_NEEDS_CONFIRMATION
    ]

    return {
        "requirements": sorted(req_ids),
        "drifted_markers": sorted(drifted),
        "stale_markers": stale_markers,
        "missing_markers": missing_markers,
        "conflicts": conflicts_needing,
        "missing_relations": sorted(missing),
    }


def probe_fixture() -> Dict[str, Any]:
    """对共同 fixture 的刻意不一致场景直接运行探针（便利入口）。"""
    return probe(from_bundle())
