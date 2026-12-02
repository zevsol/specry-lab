"""对话流增量沉淀事实源的最小实现。

本方案的事实源不是一份"当前状态对象"，而是一条**有序事件流**：每条事件都是对话中的
一次显式标注（新增 / 修正 / 变更 / 冲突），当前状态视图在需要时**按需重放重建**，不
在事件之外另存一份可被悄悄篡改的"事实表"。

事件类型（本实验的窄子集，全部为结构化 Mock 事件，不接真实模型）：

- ``version``        ：基线版本标签（第一条事件）；
- ``fact_add``       ：新增一条需求事实；
- ``fact_correct``   ：修正某条已存在事实的某个字段（增量）；
- ``marker_add``     ：新增一条关联实现标记；
- ``marker_correct`` ：修正某条实现标记的状态（人工确认同步/过期/缺失）；
- ``change``         ：记录一次变更（改了哪个字段、与哪些标记相关），**只记录不落地**；
- ``conflict``       ：记录一条待确认冲突。

关键机制差异（对照 ``json_graph.py`` 与 ``markdown_hybrid.py``）：

- 视图**按需重放重建**：``requirements_view`` / ``markers_view`` / ``state_view`` 等
  都不读一份缓存事实表，而是从事件流重放得到，因此事件追加之后视图自动更新。
- **不自动传播**：``apply_change`` 追加 ``change`` 事件（记录变更）与 ``fact_correct``
  事件（把字段改动落到事实），但**不会**自动把受影响的同步标记置为 ``stale``；需要人
  后续追加 ``marker_correct`` 事件（``record_marker_status``）才能消除漂移。这与
  markdown 方案的 ``manual_edits_required`` 语义一致，区别在于这里用一条新事件表达。
- 冲突不默默覆盖：``conflict`` 事件以 ``needs_confirmation`` 呈现，供后续人工判断；可通过
  ``record_conflict`` 追加新的待确认冲突（按 id 去重），不改变任何事实或标记状态。

``explicit_edit_count`` 口径：``len(manual_edits_required) + len(missing_relations)``，
与 json 方案的 ``len(propagated) + len(missing_relations)``、markdown 方案的
``len(manual_edits_required) + len(missing_relations)`` 对应，都表示"本次变更后仍需
人工显式处理的对象数"，事实字段本身由变更直接写入、不重复计入。该计数只表示本实验
中的显式修改步骤，不外推生产工时。

探针只检查**被记录的关系**（change 事件里的 ``related_marker_ids``），不解析也不运行
真实代码；未登记的关系对本方案不可见（见 ``fixture.py`` 的说明）。

本模块不访问网络、不调用 LLM 或付费 API；重复事件按 id 去重，因此重复重放与重复序列化
得到完全相同的结果；所有视图返回深拷贝。事件流按**到达顺序**追加，修正事件（
``fact_correct`` / ``marker_correct``）可能先于目标事实/标记到达：重放时先挂起，待目标
出现后按到达顺序应用；目标始终未出现的修正记入 ``dangling_corrections``，由
``inspect_state`` 暴露，不静默丢弃。
"""

from __future__ import annotations

import copy
import json
from typing import Any, Dict, List, Optional

import fixture

# 事件类型标签（对话流增量沉淀的窄子集）
EVENT_VERSION = "version"
EVENT_FACT_ADD = "fact_add"
EVENT_FACT_CORRECT = "fact_correct"
EVENT_MARKER_ADD = "marker_add"
EVENT_MARKER_CORRECT = "marker_correct"
EVENT_CHANGE = "change"
EVENT_CONFLICT = "conflict"


def _split_criteria(value: Any) -> List[str]:
    """把以中文/半角分号拼接的验收标准拆成列表（本实验的窄子集约定）。"""
    normalized = str(value).replace("；", ";")
    return [part.strip() for part in normalized.split(";") if part.strip()]


def _apply_field(fact: Dict[str, Any], field: str, new_value: Any) -> None:
    """把一次修正写到需求事实的当前状态上。"""
    if field == "acceptance_criteria":
        fact["acceptance_criteria"] = _split_criteria(new_value)
    else:
        fact[field] = new_value


def _coerce_change(event: Any) -> Dict[str, Any]:
    """接受 fixture.ChangeEvent 或等价的 dict，返回规范化的变更字典。"""
    if hasattr(event, "as_dict"):
        data = event.as_dict()
    elif isinstance(event, dict):
        data = dict(event)
    else:
        raise TypeError("event 必须是 fixture.ChangeEvent 或 dict")

    for key in ("id", "requirement_id", "field", "old_value", "new_value"):
        if key not in data:
            raise ValueError(f"event 缺少必需字段: {key}")
    data["related_marker_ids"] = list(data.get("related_marker_ids", []))
    return data


def _coerce_conflict(conflict: Any) -> Dict[str, Any]:
    """接受 fixture.ConflictRecord 或等价的 dict，返回规范化的冲突字典。"""
    if hasattr(conflict, "as_dict"):
        data = conflict.as_dict()
    elif isinstance(conflict, dict):
        data = dict(conflict)
    else:
        raise TypeError("conflict 必须是 fixture.ConflictRecord 或 dict")

    for key in ("id", "requirement_id", "source_a", "source_b", "summary"):
        if key not in data:
            raise ValueError(f"conflict 缺少必需字段: {key}")
    data.setdefault("resolution", fixture.RESOLUTION_NEEDS_CONFIRMATION)
    return data


def build_log(bundle: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """由共同 fixture 构造事件流，不应用任何修改。

    刻意不一致项（IMPL-002 仍 synced 却被 CHG-001 关联）被原样保留为事件：
    ``change`` 事件只记录、不落地，因此重放后 REQ-002 的事实仍保持原始值，交由
    ``inspect_state`` 的漂移探针暴露。
    """
    if bundle is None:
        bundle = fixture.build_fixture_bundle()

    events: List[Dict[str, Any]] = []
    events.append(
        {"type": EVENT_VERSION, "version": bundle.get("version", fixture.FIXTURE_VERSION)}
    )
    for fact in bundle["requirement_facts"]:
        events.append(
            {
                "type": EVENT_FACT_ADD,
                "id": fact.id,
                "title": fact.title,
                "description": fact.description,
                "acceptance_criteria": list(fact.acceptance_criteria),
                "version": fact.version,
            }
        )
    for marker in bundle["implementation_markers"]:
        events.append(
            {
                "type": EVENT_MARKER_ADD,
                "id": marker.id,
                "requirement_id": marker.requirement_id,
                "status": marker.status,
                "note": marker.note,
            }
        )
    for event in bundle["change_events"]:
        events.append(
            {
                "type": EVENT_CHANGE,
                "id": event.id,
                "requirement_id": event.requirement_id,
                "field": event.field,
                "old_value": event.old_value,
                "new_value": event.new_value,
                "related_marker_ids": list(event.related_marker_ids),
            }
        )
    for conflict in bundle["conflicts"]:
        events.append(
            {
                "type": EVENT_CONFLICT,
                "id": conflict.id,
                "requirement_id": conflict.requirement_id,
                "source_a": conflict.source_a,
                "source_b": conflict.source_b,
                "summary": conflict.summary,
                "resolution": conflict.resolution,
            }
        )
    return events


def replay(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    """按序重放事件流，重建当前状态。

    返回：
    - ``version``：基线版本标签；
    - ``facts`` / ``markers`` / ``changes`` / ``conflicts``：以 id 为键、按首次出现
      顺序排列的当前状态映射；
    - ``dangling_corrections``：目标事实/标记始终未出现的修正事件，供漂移探针暴露。

    重放规则：
    - ``fact_add`` / ``marker_add`` / ``change`` / ``conflict``：按 id 覆盖（重复写入
      不产生重复条目，最后一次写入胜出）；
    - ``fact_correct``：把字段修正落到目标事实；目标事实尚未出现时挂起，待其出现后
      按到达顺序应用；始终未出现则记入 ``dangling_corrections``；
    - ``marker_correct``：把状态修正落到目标标记；目标标记尚未出现时同样挂起，规则
      与 ``fact_correct`` 一致。
    """
    facts: Dict[str, Dict[str, Any]] = {}
    markers: Dict[str, Dict[str, Any]] = {}
    changes: Dict[str, Dict[str, Any]] = {}
    conflicts: Dict[str, Dict[str, Any]] = {}
    version = fixture.FIXTURE_VERSION

    pending_fact: Dict[str, List[Dict[str, Any]]] = {}
    pending_marker: Dict[str, List[Dict[str, Any]]] = {}

    def _apply_pending_fact(fact_id: str) -> None:
        for correction in pending_fact.pop(fact_id, []):
            _apply_field(facts[fact_id], correction["field"], correction["new_value"])

    def _apply_pending_marker(marker_id: str) -> None:
        for correction in pending_marker.pop(marker_id, []):
            markers[marker_id]["status"] = correction["status"]
            if "note" in correction:
                markers[marker_id]["note"] = correction["note"]

    for event in events:
        etype = event.get("type")
        if etype == EVENT_VERSION:
            version = event.get("version", version)
        elif etype == EVENT_FACT_ADD:
            facts[event["id"]] = {
                "id": event["id"],
                "title": event["title"],
                "description": event["description"],
                "acceptance_criteria": list(event.get("acceptance_criteria", [])),
                "version": event.get("version", version),
            }
            _apply_pending_fact(event["id"])
        elif etype == EVENT_FACT_CORRECT:
            if event["requirement_id"] in facts:
                _apply_field(
                    facts[event["requirement_id"]], event["field"], event["new_value"]
                )
            else:
                pending_fact.setdefault(event["requirement_id"], []).append(
                    {"field": event["field"], "new_value": event["new_value"]}
                )
        elif etype == EVENT_MARKER_ADD:
            markers[event["id"]] = {
                "id": event["id"],
                "requirement_id": event["requirement_id"],
                "status": event["status"],
                "note": event.get("note", ""),
            }
            _apply_pending_marker(event["id"])
        elif etype == EVENT_MARKER_CORRECT:
            if event["id"] in markers:
                markers[event["id"]]["status"] = event["status"]
                if "note" in event:
                    markers[event["id"]]["note"] = event["note"]
            else:
                correction: Dict[str, Any] = {"status": event["status"]}
                if "note" in event:
                    correction["note"] = event["note"]
                pending_marker.setdefault(event["id"], []).append(correction)
        elif etype == EVENT_CHANGE:
            changes[event["id"]] = {
                "id": event["id"],
                "requirement_id": event["requirement_id"],
                "field": event["field"],
                "old_value": event["old_value"],
                "new_value": event["new_value"],
                "related_marker_ids": list(event.get("related_marker_ids", [])),
            }
        elif etype == EVENT_CONFLICT:
            conflicts[event["id"]] = {
                "id": event["id"],
                "requirement_id": event["requirement_id"],
                "source_a": event["source_a"],
                "source_b": event["source_b"],
                "summary": event["summary"],
                "resolution": event["resolution"],
            }

    dangling_corrections: List[Dict[str, str]] = []
    for fact_id in pending_fact:
        dangling_corrections.append({"type": EVENT_FACT_CORRECT, "target": fact_id})
    for marker_id in pending_marker:
        dangling_corrections.append({"type": EVENT_MARKER_CORRECT, "target": marker_id})

    return {
        "version": version,
        "facts": facts,
        "markers": markers,
        "changes": changes,
        "conflicts": conflicts,
        "dangling_corrections": dangling_corrections,
    }


def _project_state_view(state: Dict[str, Any]) -> List[Dict[str, Any]]:
    """由重建出的状态投影出当前视图：每条需求及其关联实现标记。"""
    markers_by_req: Dict[str, List[Dict[str, Any]]] = {}
    for marker in state["markers"].values():
        markers_by_req.setdefault(marker["requirement_id"], []).append(
            {
                "id": marker["id"],
                "status": marker["status"],
                "note": marker.get("note", ""),
            }
        )

    view: List[Dict[str, Any]] = []
    for fact in state["facts"].values():
        view.append(
            {
                "requirement_id": fact["id"],
                "title": fact["title"],
                "description": fact["description"],
                "acceptance_criteria": list(fact["acceptance_criteria"]),
                "markers": markers_by_req.get(fact["id"], []),
            }
        )
    return view


def rebuild_view(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """按需重建当前状态视图（不读任何缓存事实表）。"""
    return _project_state_view(replay(events))


def _event_key(event: Dict[str, Any]) -> tuple:
    """事件去重键：fact_correct 以 change_id 标识，其余以 (type, id) 标识。"""
    if event.get("type") == EVENT_FACT_CORRECT:
        return (EVENT_FACT_CORRECT, event.get("change_id"))
    return (event.get("type"), event.get("id"))


def _replace_or_append(events: List[Dict[str, Any]], event: Dict[str, Any]) -> None:
    """按去重键追加事件；同键事件已在流中时原地替换，避免重复事件让流无界增长。"""
    key = _event_key(event)
    for index, existing in enumerate(events):
        if _event_key(existing) == key:
            events[index] = event
            return
    events.append(event)


class ConversationLog:
    """对话流增量沉淀事实源的读写与投影接口。

    事实源为事件流（``self._events``），只暴露两个测试接口：``apply_change``（追加
    变更与事实修正事件）与 ``inspect_state``（漂移探针），加上若干只读视图（按需
    重放重建，深拷贝投影）。
    """

    def __init__(self, events: Optional[List[Dict[str, Any]]] = None):
        self._events = copy.deepcopy(events) if events is not None else build_log()

    # ------------------------------------------------------------------
    # 事实源访问
    # ------------------------------------------------------------------

    def to_events(self) -> List[Dict[str, Any]]:
        """返回事件流深拷贝（事实源本身）。"""
        return copy.deepcopy(self._events)

    def serialize(self) -> str:
        """把事件流序列化为稳定 JSON，重复调用得到相同字节。"""
        return json.dumps(self._events, sort_keys=True, ensure_ascii=False)

    def _state(self) -> Dict[str, Any]:
        return replay(self._events)

    # ------------------------------------------------------------------
    # 只读视图：一律按需重放重建并返回深拷贝。
    # ------------------------------------------------------------------

    def requirements_view(self) -> List[Dict[str, Any]]:
        return [copy.deepcopy(fact) for fact in self._state()["facts"].values()]

    def markers_view(self) -> List[Dict[str, Any]]:
        return [copy.deepcopy(marker) for marker in self._state()["markers"].values()]

    def changes_view(self) -> List[Dict[str, Any]]:
        return [copy.deepcopy(change) for change in self._state()["changes"].values()]

    def conflicts_view(self) -> List[Dict[str, Any]]:
        return [copy.deepcopy(conflict) for conflict in self._state()["conflicts"].values()]

    def state_view(self) -> List[Dict[str, Any]]:
        return rebuild_view(self._events)

    # ------------------------------------------------------------------
    # 写入（追加增量事件，不自动传播）
    # ------------------------------------------------------------------

    def apply_change(self, event: Any) -> Dict[str, Any]:
        """应用一次修改，追加 ``change`` 与 ``fact_correct`` 事件，返回操作轨迹。

        行为：
        1. 追加 ``change`` 事件（记录变更与相关标记，按 id 去重）；
        2. 需求存在时追加 ``fact_correct`` 事件，把字段改动落到事实（按 change_id
           去重）；
        3. **不自动**把受影响标记置为 stale——改为在轨迹里报告
           ``manual_edits_required``，由人通过 ``record_marker_status`` 追加修正事件；
        4. 引用不存在的需求或标记时记入 ``missing_relations``，不崩溃、不静默跳过。

        轨迹字段：
        - ``updated``：事实字段是否会被本次变更落地；
        - ``manual_edits_required``：受变更影响且仍为 ``synced`` 的实现标记（需人工
          追加 ``marker_correct``，本方案不自动传播）；
        - ``missing_relations``：引用但事件流重建状态中不存在的需求/标记 id；
        - ``explicit_edit_count``：本次变更后仍需人工显式处理的对象数 =
          ``len(manual_edits_required) + len(missing_relations)``，各计 1；事实字段
          本身由本次变更直接落地，不重复计入。
        """
        ev = _coerce_change(event)
        state = self._state()
        trace: Dict[str, Any] = {
            "event_id": ev["id"],
            "requirement_id": ev["requirement_id"],
            "field": ev["field"],
            "updated": False,
            "manual_edits_required": [],
            "missing_relations": [],
            "explicit_edit_count": 0,
        }

        requirement = state["facts"].get(ev["requirement_id"])
        if requirement is None:
            trace["missing_relations"].append(ev["requirement_id"])
        else:
            trace["updated"] = True
            for marker_id in ev["related_marker_ids"]:
                marker = state["markers"].get(marker_id)
                if marker is None:
                    if marker_id not in trace["missing_relations"]:
                        trace["missing_relations"].append(marker_id)
                elif (
                    marker["status"] == fixture.STATUS_SYNCED
                    and marker_id not in trace["manual_edits_required"]
                ):
                    trace["manual_edits_required"].append(marker_id)

        trace["explicit_edit_count"] = len(trace["manual_edits_required"]) + len(
            trace["missing_relations"]
        )

        _replace_or_append(
            self._events,
            {
                "type": EVENT_CHANGE,
                "id": ev["id"],
                "requirement_id": ev["requirement_id"],
                "field": ev["field"],
                "old_value": ev["old_value"],
                "new_value": ev["new_value"],
                "related_marker_ids": list(ev["related_marker_ids"]),
            },
        )
        if requirement is not None:
            _replace_or_append(
                self._events,
                {
                    "type": EVENT_FACT_CORRECT,
                    "change_id": ev["id"],
                    "requirement_id": ev["requirement_id"],
                    "field": ev["field"],
                    "new_value": ev["new_value"],
                },
            )
        return trace

    def record_marker_status(self, marker_id: str, new_status: str) -> Dict[str, Any]:
        """人工维护：追加一条 ``marker_correct`` 事件（本方案没有自动传播）。

        返回 ``updated`` 表示标记是否存在于重建状态并被修正；找不到时返回
        ``updated=False``。
        """
        state = self._state()
        marker = state["markers"].get(marker_id)
        if marker is None:
            return {
                "marker_id": marker_id,
                "old_status": None,
                "new_status": new_status,
                "updated": False,
            }
        old_status = marker["status"]
        _replace_or_append(
            self._events,
            {"type": EVENT_MARKER_CORRECT, "id": marker_id, "status": new_status},
        )
        return {
            "marker_id": marker_id,
            "old_status": old_status,
            "new_status": new_status,
            "updated": True,
        }

    def record_conflict(self, conflict: Any) -> Dict[str, Any]:
        """记录一条待确认冲突：追加 ``conflict`` 事件（按 id 去重），不默默覆盖事实。

        冲突只以 ``needs_confirmation`` 呈现，不改变任何事实或标记状态；重复记录同一
        conflict id 只更新内容、不重复追加事件，事件流保持确定。返回操作轨迹：
        ``conflict_id`` / ``requirement_id`` / ``resolution``。
        """
        ev = _coerce_conflict(conflict)
        _replace_or_append(
            self._events,
            {
                "type": EVENT_CONFLICT,
                "id": ev["id"],
                "requirement_id": ev["requirement_id"],
                "source_a": ev["source_a"],
                "source_b": ev["source_b"],
                "summary": ev["summary"],
                "resolution": ev["resolution"],
            },
        )
        return {
            "conflict_id": ev["id"],
            "requirement_id": ev["requirement_id"],
            "resolution": ev["resolution"],
        }

    # ------------------------------------------------------------------
    # 漂移探针
    # ------------------------------------------------------------------

    def inspect_state(self) -> Dict[str, Any]:
        """漂移探针：按需重建状态后检查被记录的关系，返回可见的不一致。

        返回：
        - ``requirements``：需求 id 列表；
        - ``drifted_markers``：仍为 synced 却被变更事件显式关联的标记（标记与事实脱节）；
        - ``stale_markers`` / ``missing_markers``：当前状态为 stale / missing 的标记；
        - ``conflicts``：需要人工确认的冲突记录；
        - ``missing_relations``：被引用但重建状态中不存在的需求/标记 id（含目标始终
          未出现的悬空修正）。
        """
        state = self._state()
        facts = state["facts"]
        markers = state["markers"]
        changes = state["changes"]
        conflicts = state["conflicts"]

        req_ids = sorted(facts.keys())
        req_set = set(req_ids)

        missing: set = set()
        drifted: List[str] = []
        drifted_seen: set = set()

        for marker in markers.values():
            if marker["requirement_id"] not in req_set:
                missing.add(marker["requirement_id"])

        for change in changes.values():
            if change["requirement_id"] not in req_set:
                missing.add(change["requirement_id"])
                continue
            for marker_id in change["related_marker_ids"]:
                marker = markers.get(marker_id)
                if marker is None:
                    missing.add(marker_id)
                elif (
                    marker["status"] == fixture.STATUS_SYNCED
                    and marker_id not in drifted_seen
                ):
                    drifted.append(marker_id)
                    drifted_seen.add(marker_id)

        for conflict in conflicts.values():
            if conflict["requirement_id"] not in req_set:
                missing.add(conflict["requirement_id"])

        for correction in state.get("dangling_corrections", []):
            missing.add(correction["target"])

        stale_markers = sorted(
            m["id"] for m in markers.values() if m["status"] == fixture.STATUS_STALE
        )
        missing_markers = sorted(
            m["id"] for m in markers.values() if m["status"] == fixture.STATUS_MISSING
        )
        conflicts_needing = [
            copy.deepcopy(c)
            for c in conflicts.values()
            if c["resolution"] == fixture.RESOLUTION_NEEDS_CONFIRMATION
        ]

        return {
            "requirements": req_ids,
            "drifted_markers": sorted(drifted),
            "stale_markers": stale_markers,
            "missing_markers": missing_markers,
            "conflicts": conflicts_needing,
            "missing_relations": sorted(missing),
        }
