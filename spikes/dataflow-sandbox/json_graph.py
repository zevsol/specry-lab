"""JSON 风格节点/关系图谱事实源的最小实现。

用内存 JSON 对象（``nodes`` + ``relations``）保存共同 fixture 的事实与显式关系，
再由事实自动投影出只读视图；修改通过对象更新自动传播到受影响的实现标记。

探针只检查**被记录的关系**（affects / implements / flags / modifies），不解析也不
运行真实代码；未登记在 ``related_marker_ids`` 中的依赖对本方案不可见（见
``fixture.py`` 的说明）。

冲突不默默覆盖：本模块把 ``fixture`` 中的冲突记录作为 ``conflict`` 节点保留，并由
``inspect_state`` 以 ``needs_confirmation`` 呈现，供后续人工判断；常规的自动传播
（synced -> stale）会在操作轨迹中逐条列出，不留隐式改动。

每次 ``apply_change`` 在轨迹里额外记录 ``explicit_edit_count``——本次变更后仍需人工
显式编辑/确认的对象数，口径为「过期标记数 + 未知引用数」，各计 1；事实字段本身由
本次变更直接写入，不重复计入。该计数只表示本实验中的显式修改步骤，不外推生产工时。

本模块不访问网络、不调用 LLM 或付费 API。所有视图返回深拷贝，调用方对视图的修改
不会反向污染事实源；序列化固定键顺序，重复序列化得到完全相同的字节。
"""

from __future__ import annotations

import copy
import json
from typing import Any, Dict, List, Optional

import fixture

# 节点类型标签
NODE_REQUIREMENT = "requirement"
NODE_MARKER = "implementation_marker"
NODE_CHANGE = "change_event"
NODE_CONFLICT = "conflict"

# 关系类型标签
REL_IMPLEMENTS = "implements"   # implementation_marker -> requirement
REL_MODIFIES = "modifies"       # change_event -> requirement
REL_AFFECTS = "affects"         # change_event -> implementation_marker
REL_FLAGS = "flags"             # conflict -> requirement


def _split_criteria(value: Any) -> List[str]:
    """把以中文/半角分号拼接的验收标准拆成列表（本实验的窄子集约定）。"""
    normalized = str(value).replace("；", ";")
    return [part.strip() for part in normalized.split(";") if part.strip()]


def _apply_field(node: Dict[str, Any], field: str, new_value: Any) -> None:
    """把一次修改写到需求事实节点上。"""
    if field == "acceptance_criteria":
        node["acceptance_criteria"] = _split_criteria(new_value)
    else:
        node[field] = new_value


def _add_relation(
    relations: List[Dict[str, str]], rel_type: str, source: str, target: str
) -> None:
    """去重地追加一条关系，避免重复事件制造重复边。"""
    rel = {"type": rel_type, "from": source, "to": target}
    if rel not in relations:
        relations.append(rel)


def _explicit_edit_count(propagated: List[str], missing_relations: List[str]) -> int:
    """需要显式编辑/确认的对象数：过期标记与未知引用各计 1。

    该口径只统计本次变更后仍需人工处理的对象；事实字段本身由本次变更直接写入，
    不重复计入。只表示本实验中的显式修改步骤，不外推生产工作量。
    """
    return len(propagated) + len(missing_relations)


def _requirement_node(fact: fixture.RequirementFact) -> Dict[str, Any]:
    node = fact.as_dict()
    node["type"] = NODE_REQUIREMENT
    return node


def _marker_node(marker: fixture.ImplementationMarker) -> Dict[str, Any]:
    node = marker.as_dict()
    node["type"] = NODE_MARKER
    return node


def _change_node(event: fixture.ChangeEvent) -> Dict[str, Any]:
    node = event.as_dict()
    node["type"] = NODE_CHANGE
    return node


def _conflict_node(conflict: fixture.ConflictRecord) -> Dict[str, Any]:
    node = conflict.as_dict()
    node["type"] = NODE_CONFLICT
    return node


def build_graph(bundle: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """由共同 fixture 构造 JSON 图谱：节点按 id 索引，关系以有序列表保存。

    不应用任何修改，只把事实、实现标记、修改事件与冲突记录原样落成节点和显式关系；
    因此 fixture 中刻意注入的不一致（IMPL-002 仍 synced 却被 CHG-001 affects）会原样
    保留，交由 ``inspect_state`` 的漂移探针暴露。
    """
    if bundle is None:
        bundle = fixture.build_fixture_bundle()

    nodes: Dict[str, Dict[str, Any]] = {}
    relations: List[Dict[str, str]] = []

    for fact in bundle["requirement_facts"]:
        nodes[fact.id] = _requirement_node(fact)
    for marker in bundle["implementation_markers"]:
        nodes[marker.id] = _marker_node(marker)
        relations.append(
            {"type": REL_IMPLEMENTS, "from": marker.id, "to": marker.requirement_id}
        )
    for event in bundle["change_events"]:
        nodes[event.id] = _change_node(event)
        relations.append(
            {"type": REL_MODIFIES, "from": event.id, "to": event.requirement_id}
        )
        for marker_id in event.related_marker_ids:
            relations.append({"type": REL_AFFECTS, "from": event.id, "to": marker_id})
    for conflict in bundle["conflicts"]:
        nodes[conflict.id] = _conflict_node(conflict)
        relations.append(
            {"type": REL_FLAGS, "from": conflict.id, "to": conflict.requirement_id}
        )

    return {
        "version": bundle.get("version", fixture.FIXTURE_VERSION),
        "nodes": nodes,
        "relations": relations,
    }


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
    data.setdefault("related_marker_ids", [])
    return data


class JsonGraph:
    """JSON 图谱事实源的读写与投影接口。

    只暴露两个测试接口：``apply_change``（写入并传播）与 ``inspect_state``（漂移
    探针），加上若干只读视图（深拷贝投影）。
    """

    def __init__(self, graph: Optional[Dict[str, Any]] = None):
        self._graph = graph if graph is not None else build_graph()

    # ------------------------------------------------------------------
    # 只读视图：一律返回深拷贝，调用方改动不会污染事实源。
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        return copy.deepcopy(self._graph)

    def serialize(self) -> str:
        return json.dumps(self._graph, sort_keys=True, ensure_ascii=False)

    def requirements_view(self) -> List[Dict[str, Any]]:
        return [
            copy.deepcopy(node)
            for node in self._graph["nodes"].values()
            if node["type"] == NODE_REQUIREMENT
        ]

    def markers_view(self) -> List[Dict[str, Any]]:
        return [
            copy.deepcopy(node)
            for node in self._graph["nodes"].values()
            if node["type"] == NODE_MARKER
        ]

    def changes_view(self) -> List[Dict[str, Any]]:
        return [
            copy.deepcopy(node)
            for node in self._graph["nodes"].values()
            if node["type"] == NODE_CHANGE
        ]

    def conflicts_view(self) -> List[Dict[str, Any]]:
        return [
            copy.deepcopy(node)
            for node in self._graph["nodes"].values()
            if node["type"] == NODE_CONFLICT
        ]

    def relations_view(self) -> List[Dict[str, str]]:
        return copy.deepcopy(self._graph["relations"])

    def state_view(self) -> List[Dict[str, Any]]:
        """由事实自动投影出当前状态：每条需求及其关联实现标记。"""
        nodes = self._graph["nodes"]
        markers_by_req: Dict[str, List[Dict[str, Any]]] = {}
        for rel in self._graph["relations"]:
            if rel["type"] != REL_IMPLEMENTS:
                continue
            marker = nodes.get(rel["from"])
            if marker is None or marker["type"] != NODE_MARKER:
                continue
            markers_by_req.setdefault(rel["to"], []).append(
                {
                    "id": marker["id"],
                    "status": marker["status"],
                    "note": marker.get("note", ""),
                }
            )

        view: List[Dict[str, Any]] = []
        for node in nodes.values():
            if node["type"] != NODE_REQUIREMENT:
                continue
            view.append(
                {
                    "requirement_id": node["id"],
                    "title": node["title"],
                    "description": node["description"],
                    "acceptance_criteria": list(node["acceptance_criteria"]),
                    "markers": markers_by_req.get(node["id"], []),
                }
            )
        return view

    # ------------------------------------------------------------------
    # 写入与传播
    # ------------------------------------------------------------------

    def apply_change(self, event: Any) -> Dict[str, Any]:
        """应用一次修改并自动传播，返回操作轨迹。

        行为：
        1. 把修改写到需求事实节点（写入事实源）；
        2. 把事件记为节点，并建立 modifies / affects 显式关系（去重）；
        3. 自动传播：受影响且仍为 ``synced`` 的实现标记被标记为 ``stale``；
        4. 引用了图谱中不存在的需求或标记时，记入 ``missing_relations``，不崩溃、
           不静默跳过。

        轨迹字段：
        - ``updated``：事实字段是否被写入；
        - ``propagated``：被自动标记为 stale 的实现标记（需人工改实现以重新同步）；
        - ``missing_relations``：引用但图谱中不存在的需求/标记 id（需人工补全或确认）；
        - ``explicit_edit_count``：本次变更后仍需显式编辑的对象数 = 过期标记 + 未知
          引用，各计 1；事实字段本身由本次变更写入，不重复计入。

        轨迹仅记录本实验中的显式修改步骤，不代表生产工作量。
        """
        ev = _coerce_change(event)
        trace: Dict[str, Any] = {
            "event_id": ev["id"],
            "requirement_id": ev["requirement_id"],
            "field": ev["field"],
            "updated": False,
            "propagated": [],
            "missing_relations": [],
            "explicit_edit_count": 0,
        }
        nodes = self._graph["nodes"]

        requirement = nodes.get(ev["requirement_id"])
        if requirement is None or requirement.get("type") != NODE_REQUIREMENT:
            trace["missing_relations"].append(ev["requirement_id"])
            self._record_change_node(ev, add_modifies=False, add_affects=False)
            trace["explicit_edit_count"] = _explicit_edit_count(
                trace["propagated"], trace["missing_relations"]
            )
            return trace

        _apply_field(requirement, ev["field"], ev["new_value"])
        trace["updated"] = True
        self._record_change_node(ev, add_modifies=True, add_affects=True)

        for marker_id in ev["related_marker_ids"]:
            marker = nodes.get(marker_id)
            if marker is None or marker.get("type") != NODE_MARKER:
                trace["missing_relations"].append(marker_id)
                continue
            if marker["status"] == fixture.STATUS_SYNCED:
                marker["status"] = fixture.STATUS_STALE
                trace["propagated"].append(marker_id)

        trace["explicit_edit_count"] = _explicit_edit_count(
            trace["propagated"], trace["missing_relations"]
        )
        return trace

    def _record_change_node(
        self, ev: Dict[str, Any], add_modifies: bool, add_affects: bool
    ) -> None:
        """把变更事件写入节点表并建立关系；重复事件只更新内容，不重复加边。"""
        nodes = self._graph["nodes"]
        relations = self._graph["relations"]
        node = {
            "type": NODE_CHANGE,
            "id": ev["id"],
            "requirement_id": ev["requirement_id"],
            "field": ev["field"],
            "old_value": ev["old_value"],
            "new_value": ev["new_value"],
            "related_marker_ids": list(ev["related_marker_ids"]),
        }
        if ev["id"] in nodes:
            nodes[ev["id"]].update(node)
        else:
            nodes[ev["id"]] = node

        if add_modifies:
            _add_relation(relations, REL_MODIFIES, ev["id"], ev["requirement_id"])
        if add_affects:
            for marker_id in ev["related_marker_ids"]:
                _add_relation(relations, REL_AFFECTS, ev["id"], marker_id)

    # ------------------------------------------------------------------
    # 漂移探针
    # ------------------------------------------------------------------

    def inspect_state(self) -> Dict[str, Any]:
        """漂移探针：检查被记录的关系，返回当前状态与可见的不一致。

        返回：
        - ``requirements``：需求 id 列表；
        - ``drifted_markers``：仍为 synced 却被变更事件 affects 的标记（标记与事实脱节）；
        - ``stale_markers`` / ``missing_markers``：当前状态为 stale / missing 的标记；
        - ``conflicts``：需要人工确认的冲突记录；
        - ``missing_relations``：关系两端引用但图谱中不存在的节点 id。
        """
        nodes = self._graph["nodes"]
        relations = self._graph["relations"]

        missing: List[str] = []
        drifted: List[str] = []
        drifted_seen = set()
        for rel in relations:
            source = nodes.get(rel["from"])
            target = nodes.get(rel["to"])
            if source is None:
                missing.append(rel["from"])
            if target is None:
                missing.append(rel["to"])
            if (
                rel["type"] == REL_AFFECTS
                and target is not None
                and target.get("type") == NODE_MARKER
                and target["status"] == fixture.STATUS_SYNCED
                and target["id"] not in drifted_seen
            ):
                drifted.append(target["id"])
                drifted_seen.add(target["id"])

        stale_markers = sorted(
            node["id"]
            for node in nodes.values()
            if node["type"] == NODE_MARKER and node["status"] == fixture.STATUS_STALE
        )
        missing_markers = sorted(
            node["id"]
            for node in nodes.values()
            if node["type"] == NODE_MARKER and node["status"] == fixture.STATUS_MISSING
        )
        conflicts = [
            copy.deepcopy(node)
            for node in nodes.values()
            if node["type"] == NODE_CONFLICT
        ]
        requirements = sorted(
            node["id"] for node in nodes.values() if node["type"] == NODE_REQUIREMENT
        )

        return {
            "requirements": requirements,
            "drifted_markers": sorted(drifted),
            "stale_markers": stale_markers,
            "missing_markers": missing_markers,
            "conflicts": conflicts,
            "missing_relations": sorted(set(missing)),
        }
