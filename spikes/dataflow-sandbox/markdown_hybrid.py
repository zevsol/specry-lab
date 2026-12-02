"""Markdown + 局部结构化元数据事实源的最小实现。

用**普通文本**（标题、段落、列表）表达需求事实，用**局部结构化标记**（HTML 注释
``<!-- specry:... -->``）表达机器可提取的关系与状态：实现标记指向哪条需求、标记当前
状态、修改事件改了哪个字段并与哪些标记相关、冲突的待确认结论。这样人可以直接编辑
散文，机器可以解析注释元数据，二者同处一份文档。

本模块**只处理实验定义的窄子集**，不引入通用 Markdown 解析器；注释元数据使用
``key="value"`` 形式，值必须不含双引号（共同 fixture 保证这一点）。不解析任意
Markdown，也不声称文档状态代表真实仓库一致性。

与 ``json_graph.py`` 的关键差异：**不自动传播**。修改一条需求事实后，受影响的实现
标记不会自动变为 ``stale``——它们仍停留在散文/元数据里的原状态，需要人手动把标记
状态改掉（见 ``update_marker_status``）。因此 ``apply_change`` 的轨迹用
``manual_edits_required`` 报告「本次变更后仍需人工编辑的同步标记」，而非 json 方案
的 ``propagated``。冲突同样不默默覆盖，由 ``inspect_state`` 以 ``needs_confirmation``
呈现；此外 ``inspect_state`` 检测标题（手工文本）与 requirement 注释（结构化标记）
的 id 不一致（``text_marker_conflicts``），只呈现、不覆盖任何一层。

``explicit_edit_count`` 口径：``len(manual_edits_required) + len(missing_relations)``，
与 json 方案的 ``len(propagated) + len(missing_relations)`` 对应，都表示「本次变更后
仍需人工显式处理的对象数」，事实字段本身由变更直接写入、不重复计入。该计数只表示
本实验中的显式修改步骤，不外推生产工时。

本模块不访问网络、不调用 LLM 或付费 API；渲染顺序固定，重复渲染得到相同字节，视图
返回深拷贝。
"""

from __future__ import annotations

import copy
import re
from typing import Any, Dict, List, Optional

import fixture

# HTML 注释与 specry 指令的边界。注释元数据是「局部结构化标记」层。
COMMENT_OPEN = "<!--"
COMMENT_CLOSE = "-->"
SPECRY_PREFIX = "specry:"

# 注释指令关键字（窄子集）
KIND_VERSION = "version"
KIND_REQUIREMENT = "requirement"
KIND_MARKER = "marker"
KIND_CHANGE = "change"
KIND_CONFLICT = "conflict"
KIND_ACCEPTANCE = "acceptance-criteria"

# 注释行整体：`<!-- specry:<kind> <attrs...> -->`
_COMMENT_RE = re.compile(r"^\s*<!--\s*specry:([a-z_-]+)(.*?)\s*-->\s*$")
# 单个属性：key="value"（值不含双引号，窄子集约定）
_ATTR_RE = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"([^"]*)"')


def _split_criteria(value: Any) -> List[str]:
    """把以中文/半角分号拼接的验收标准拆成列表（本实验的窄子集约定）。"""
    normalized = str(value).replace("；", ";")
    return [part.strip() for part in normalized.split(";") if part.strip()]


def _skip_blank(lines: List[str], idx: int) -> int:
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    return idx


def _parse_comment(line: str) -> Optional[tuple]:
    """把一条 HTML 注释解析为 (kind, attrs_text)，不是 specry 注释时返回 None。"""
    match = _COMMENT_RE.match(line)
    if match is None:
        return None
    return match.group(1), match.group(2).strip()


def _parse_attrs(text: str) -> Dict[str, str]:
    attrs: Dict[str, str] = {}
    for key, value in _ATTR_RE.findall(text):
        attrs[key] = value
    return attrs


def _requirement_from_attrs(attrs: Dict[str, str]) -> Dict[str, Any]:
    return {
        "id": attrs.get("id", ""),
        "version": attrs.get("version", ""),
        "title": "",
        "description": "",
        "acceptance_criteria": [],
    }


def _marker_from_attrs(attrs: Dict[str, str]) -> Dict[str, Any]:
    return {
        "id": attrs.get("id", ""),
        "requirement_id": attrs.get("requirement_id", ""),
        "status": attrs.get("status", ""),
        "note": attrs.get("note", ""),
    }


def _change_from_attrs(attrs: Dict[str, str]) -> Dict[str, Any]:
    related = attrs.get("related_marker_ids", "")
    marker_ids = [x.strip() for x in related.split(",") if x.strip()]
    return {
        "id": attrs.get("id", ""),
        "requirement_id": attrs.get("requirement_id", ""),
        "field": attrs.get("field", ""),
        "old_value": attrs.get("old_value", ""),
        "new_value": attrs.get("new_value", ""),
        "related_marker_ids": marker_ids,
    }


def _conflict_from_attrs(attrs: Dict[str, str]) -> Dict[str, Any]:
    return {
        "id": attrs.get("id", ""),
        "requirement_id": attrs.get("requirement_id", ""),
        "source_a": attrs.get("source_a", ""),
        "source_b": attrs.get("source_b", ""),
        "summary": attrs.get("summary", ""),
        "resolution": attrs.get("resolution", ""),
    }


def _parse_requirement_body(
    lines: List[str], idx: int, req: Dict[str, Any]
) -> tuple:
    """解析 requirement 注释之后的标题、描述段落与验收标准列表。"""
    idx = _skip_blank(lines, idx)
    if idx < len(lines):
        stripped = lines[idx].strip()
        if stripped.startswith("#"):
            title = stripped.lstrip("#").strip()
            if req.get("id") and title.startswith(req["id"]):
                title = title[len(req["id"]):].strip()
            req["title"] = title
            idx += 1

    idx = _skip_blank(lines, idx)
    description: List[str] = []
    while idx < len(lines) and lines[idx].strip():
        stripped = lines[idx].strip()
        if stripped.startswith(COMMENT_OPEN):
            break
        description.append(stripped)
        idx += 1
    req["description"] = " ".join(description)

    idx = _skip_blank(lines, idx)
    criteria: List[str] = []
    if idx < len(lines):
        parsed = _parse_comment(lines[idx].strip())
        if parsed is not None and parsed[0] == KIND_ACCEPTANCE:
            idx += 1
            while idx < len(lines):
                item = lines[idx].strip()
                if item.startswith("- "):
                    criteria.append(item[2:].strip())
                    idx += 1
                elif not item:
                    idx += 1
                else:
                    break
    req["acceptance_criteria"] = criteria
    return req, idx


def _extract_heading_id(line: str) -> Optional[str]:
    """按约定 ``## <id> <title>`` 从标题行取第一个空白分隔 token 作为标题中的 id。

    无法识别为标题或标题为空时返回 None（此时不判定为冲突）。
    """
    stripped = line.strip()
    if not stripped.startswith("#"):
        return None
    body = stripped.lstrip("#").strip()
    if not body:
        return None
    return body.split(None, 1)[0]


def _detect_text_marker_conflicts(lines: List[str]) -> List[Dict[str, str]]:
    """找出标题（手工文本）与 requirement 注释（结构化标记）就 id 不一致的记录。

    约定：每条 requirement 注释之后紧跟一行 ``## <id> <title>``；若标题行第一个
    token 与注释 ``id`` 不一致，说明人直接编辑了散文却未同步结构化标记（或反之），
    记入待确认，不默默覆盖任何一层。
    """
    conflicts: List[Dict[str, str]] = []
    total = len(lines)
    idx = 0
    while idx < total:
        parsed = _parse_comment(lines[idx].strip())
        if parsed is not None and parsed[0] == KIND_REQUIREMENT:
            comment_id = _parse_attrs(parsed[1]).get("id", "")
            j = _skip_blank(lines, idx + 1)
            if j < total:
                heading_id = _extract_heading_id(lines[j])
                if comment_id and heading_id is not None and heading_id != comment_id:
                    conflicts.append(
                        {"requirement_id": comment_id, "heading_id": heading_id}
                    )
        idx += 1
    return conflicts


def parse(document: str) -> Dict[str, Any]:
    """把 Markdown 混合文档解析为结构化数据（窄子集）。

    返回：
    - ``version``：文档基线版本标签；
    - ``requirements`` / ``markers`` / ``changes`` / ``conflicts``：四种实体列表。
    """
    data: Dict[str, Any] = {
        "version": None,
        "requirements": [],
        "markers": [],
        "changes": [],
        "conflicts": [],
    }
    lines = [line.rstrip() for line in document.splitlines()]
    idx = 0
    total = len(lines)
    while idx < total:
        stripped = lines[idx].strip()
        if stripped.startswith(COMMENT_OPEN):
            parsed = _parse_comment(stripped)
            if parsed is None:
                idx += 1
                continue
            kind, attrs_text = parsed
            if kind == KIND_VERSION:
                data["version"] = attrs_text
                idx += 1
                continue
            if kind == KIND_REQUIREMENT:
                req = _requirement_from_attrs(_parse_attrs(attrs_text))
                idx += 1
                req, idx = _parse_requirement_body(lines, idx, req)
                data["requirements"].append(req)
                continue
            if kind == KIND_MARKER:
                data["markers"].append(_marker_from_attrs(_parse_attrs(attrs_text)))
                idx += 1
                continue
            if kind == KIND_CHANGE:
                data["changes"].append(_change_from_attrs(_parse_attrs(attrs_text)))
                idx += 1
                continue
            if kind == KIND_CONFLICT:
                data["conflicts"].append(_conflict_from_attrs(_parse_attrs(attrs_text)))
                idx += 1
                continue
            # 未知 specry 指令：窄子集下忽略，不解析也不报错。
        idx += 1
    return data


def _data_from_bundle(bundle: Dict[str, Any]) -> Dict[str, Any]:
    """把共同 fixture bundle（dataclass 对象）转成可渲染的结构化 dict。"""
    data: Dict[str, Any] = {
        "version": bundle.get("version", fixture.FIXTURE_VERSION),
        "requirements": [],
        "markers": [],
        "changes": [],
        "conflicts": [],
    }
    for fact in bundle["requirement_facts"]:
        data["requirements"].append(
            {
                "id": fact.id,
                "version": fact.version,
                "title": fact.title,
                "description": fact.description,
                "acceptance_criteria": list(fact.acceptance_criteria),
            }
        )
    for marker in bundle["implementation_markers"]:
        data["markers"].append(
            {
                "id": marker.id,
                "requirement_id": marker.requirement_id,
                "status": marker.status,
                "note": marker.note,
            }
        )
    for event in bundle["change_events"]:
        data["changes"].append(
            {
                "id": event.id,
                "requirement_id": event.requirement_id,
                "field": event.field,
                "old_value": event.old_value,
                "new_value": event.new_value,
                "related_marker_ids": list(event.related_marker_ids),
            }
        )
    for conflict in bundle["conflicts"]:
        data["conflicts"].append(
            {
                "id": conflict.id,
                "requirement_id": conflict.requirement_id,
                "source_a": conflict.source_a,
                "source_b": conflict.source_b,
                "summary": conflict.summary,
                "resolution": conflict.resolution,
            }
        )
    return data


def _render(data: Dict[str, Any]) -> str:
    """把结构化 dict 渲染为 Markdown 混合文档，顺序固定、确定。"""
    out: List[str] = []
    out.append(f"<!-- specry:version {data.get('version', '')} -->")
    out.append("")

    out.append("# 需求事实")
    out.append("")
    for req in data["requirements"]:
        out.append(
            '<!-- specry:requirement id="{}" version="{}" -->'.format(
                req["id"], req.get("version", "")
            )
        )
        out.append("## {} {}".format(req["id"], req.get("title", "")).rstrip())
        out.append("")
        description = req.get("description", "")
        if description:
            out.append(description)
            out.append("")
        out.append("<!-- specry:acceptance-criteria -->")
        for item in req.get("acceptance_criteria", []):
            out.append("- {}".format(item))
        out.append("")

    out.append("# 实现标记")
    out.append("")
    for marker in data["markers"]:
        attrs = [
            'id="{}"'.format(marker["id"]),
            'requirement_id="{}"'.format(marker["requirement_id"]),
            'status="{}"'.format(marker["status"]),
        ]
        if marker.get("note"):
            attrs.append('note="{}"'.format(marker["note"]))
        out.append("<!-- specry:marker " + " ".join(attrs) + " -->")
    out.append("")

    out.append("# 变更事件")
    out.append("")
    for change in data["changes"]:
        related = ",".join(change.get("related_marker_ids", []))
        attrs = [
            'id="{}"'.format(change["id"]),
            'requirement_id="{}"'.format(change["requirement_id"]),
            'field="{}"'.format(change["field"]),
            'old_value="{}"'.format(change["old_value"]),
            'new_value="{}"'.format(change["new_value"]),
            'related_marker_ids="{}"'.format(related),
        ]
        out.append("<!-- specry:change " + " ".join(attrs) + " -->")
    out.append("")

    out.append("# 冲突记录")
    out.append("")
    for conflict in data["conflicts"]:
        attrs = [
            'id="{}"'.format(conflict["id"]),
            'requirement_id="{}"'.format(conflict["requirement_id"]),
            'source_a="{}"'.format(conflict["source_a"]),
            'source_b="{}"'.format(conflict["source_b"]),
            'summary="{}"'.format(conflict["summary"]),
            'resolution="{}"'.format(conflict["resolution"]),
        ]
        out.append("<!-- specry:conflict " + " ".join(attrs) + " -->")
    out.append("")

    return "\n".join(out).rstrip("\n") + "\n"


def render(bundle: Optional[Dict[str, Any]] = None) -> str:
    """把共同 fixture 渲染为 Markdown 混合文档。不应用任何修改，刻意不一致项原样保留。"""
    if bundle is None:
        bundle = fixture.build_fixture_bundle()
    return _render(_data_from_bundle(bundle))


def _find_requirement(data: Dict[str, Any], req_id: str) -> Optional[Dict[str, Any]]:
    for req in data["requirements"]:
        if req["id"] == req_id:
            return req
    return None


def _apply_field(req: Dict[str, Any], field: str, new_value: Any) -> None:
    """把一次修改写到需求事实的结构化表示上。"""
    if field == "acceptance_criteria":
        req["acceptance_criteria"] = _split_criteria(new_value)
    else:
        req[field] = new_value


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


def _record_change(data: Dict[str, Any], ev: Dict[str, Any]) -> None:
    """把变更事件写入文档结构；重复事件 id 只更新内容，不重复追加。"""
    change = {
        "id": ev["id"],
        "requirement_id": ev["requirement_id"],
        "field": ev["field"],
        "old_value": ev["old_value"],
        "new_value": ev["new_value"],
        "related_marker_ids": list(ev["related_marker_ids"]),
    }
    for index, existing in enumerate(data["changes"]):
        if existing["id"] == ev["id"]:
            data["changes"][index] = change
            return
    data["changes"].append(change)


class MarkdownHybrid:
    """Markdown 混合事实源的读写与投影接口。

    以 Markdown 文档字符串为事实源（人可直接编辑），通过 ``apply_change`` 写散文与
    变更元数据、``inspect_state`` 运行漂移探针，并提供只读视图（深拷贝投影）。
    """

    def __init__(self, document: Optional[str] = None):
        self._document = document if document is not None else render()

    # ------------------------------------------------------------------
    # 序列化与结构化访问
    # ------------------------------------------------------------------

    def to_text(self) -> str:
        return self._document

    def serialize(self) -> str:
        return self._document

    def to_dict(self) -> Dict[str, Any]:
        return parse(self._document)

    # ------------------------------------------------------------------
    # 只读视图：一律深拷贝，调用方改动不会污染事实源。
    # ------------------------------------------------------------------

    def requirements_view(self) -> List[Dict[str, Any]]:
        return copy.deepcopy(parse(self._document)["requirements"])

    def markers_view(self) -> List[Dict[str, Any]]:
        return copy.deepcopy(parse(self._document)["markers"])

    def changes_view(self) -> List[Dict[str, Any]]:
        return copy.deepcopy(parse(self._document)["changes"])

    def conflicts_view(self) -> List[Dict[str, Any]]:
        return copy.deepcopy(parse(self._document)["conflicts"])

    def state_view(self) -> List[Dict[str, Any]]:
        """由文档解析后投影出当前状态：每条需求及其关联实现标记。"""
        data = parse(self._document)
        markers_by_req: Dict[str, List[Dict[str, Any]]] = {}
        for marker in data["markers"]:
            markers_by_req.setdefault(marker["requirement_id"], []).append(
                {
                    "id": marker["id"],
                    "status": marker["status"],
                    "note": marker.get("note", ""),
                }
            )
        view: List[Dict[str, Any]] = []
        for req in data["requirements"]:
            view.append(
                {
                    "requirement_id": req["id"],
                    "title": req.get("title", ""),
                    "description": req.get("description", ""),
                    "acceptance_criteria": list(req.get("acceptance_criteria", [])),
                    "markers": markers_by_req.get(req["id"], []),
                }
            )
        return view

    # ------------------------------------------------------------------
    # 写入与人工维护
    # ------------------------------------------------------------------

    def apply_change(self, event: Any) -> Dict[str, Any]:
        """应用一次修改，返回操作轨迹（不自动传播到实现标记）。

        行为：
        1. 把修改写到需求事实的散文/结构化表示（写入事实源）；
        2. 把变更事件记为文档里的元数据注释（去重）；
        3. **不自动**把受影响标记置为 stale——改为在轨迹里报告
           ``manual_edits_required``，由人通过 ``update_marker_status`` 手动维护；
        4. 引用不存在的需求或标记时记入 ``missing_relations``，不崩溃、不静默跳过。

        轨迹字段：
        - ``updated``：事实字段是否被写入；
        - ``manual_edits_required``：受变更影响且仍为 ``synced`` 的实现标记（需人工
          把状态改掉，本方案不自动传播）；
        - ``missing_relations``：引用但文档中不存在的需求/标记 id；
        - ``explicit_edit_count``：本次变更后仍需人工显式处理的对象数 =
          ``len(manual_edits_required) + len(missing_relations)``，各计 1；事实字段
          本身由本次变更写入，不重复计入。
        """
        ev = _coerce_change(event)
        data = parse(self._document)
        trace: Dict[str, Any] = {
            "event_id": ev["id"],
            "requirement_id": ev["requirement_id"],
            "field": ev["field"],
            "updated": False,
            "manual_edits_required": [],
            "missing_relations": [],
            "explicit_edit_count": 0,
        }

        req = _find_requirement(data, ev["requirement_id"])
        if req is None:
            trace["missing_relations"].append(ev["requirement_id"])
        else:
            _apply_field(req, ev["field"], ev["new_value"])
            trace["updated"] = True

        _record_change(data, ev)

        if req is not None:
            marker_by_id = {m["id"]: m for m in data["markers"]}
            for marker_id in ev["related_marker_ids"]:
                marker = marker_by_id.get(marker_id)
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
        self._document = _render(data)
        return trace

    def update_marker_status(self, marker_id: str, new_status: str) -> Dict[str, Any]:
        """人工维护：把某个实现标记的状态改掉（本方案没有自动传播）。

        返回 ``updated`` 表示是否找到并改写了标记；找不到时返回 ``updated=False``。
        """
        data = parse(self._document)
        for marker in data["markers"]:
            if marker["id"] == marker_id:
                old_status = marker["status"]
                marker["status"] = new_status
                self._document = _render(data)
                return {
                    "marker_id": marker_id,
                    "old_status": old_status,
                    "new_status": new_status,
                    "updated": True,
                }
        return {
            "marker_id": marker_id,
            "old_status": None,
            "new_status": new_status,
            "updated": False,
        }

    # ------------------------------------------------------------------
    # 漂移探针
    # ------------------------------------------------------------------

    def inspect_state(self) -> Dict[str, Any]:
        """漂移探针：检查被记录的关系，返回当前状态与可见的不一致。

        返回：
        - ``requirements``：需求 id 列表；
        - ``drifted_markers``：仍为 synced 却被变更事件显式关联的标记（标记与事实脱节）；
        - ``stale_markers`` / ``missing_markers``：当前状态为 stale / missing 的标记；
        - ``conflicts``：需要人工确认的冲突记录；
        - ``missing_relations``：被引用但文档中不存在的需求/标记 id；
        - ``text_marker_conflicts``：标题（手工文本）与 requirement 注释（结构化标记）
          的 id 不一致记录，需要人工确认，不默默覆盖任何一层。
        """
        data = parse(self._document)
        req_ids = sorted(req["id"] for req in data["requirements"])
        req_set = set(req_ids)
        marker_by_id = {m["id"]: m for m in data["markers"]}

        missing: set = set()
        drifted: List[str] = []
        drifted_seen: set = set()

        for marker in data["markers"]:
            if marker["requirement_id"] not in req_set:
                missing.add(marker["requirement_id"])

        for change in data["changes"]:
            if change["requirement_id"] not in req_set:
                missing.add(change["requirement_id"])
                continue
            for marker_id in change["related_marker_ids"]:
                marker = marker_by_id.get(marker_id)
                if marker is None:
                    missing.add(marker_id)
                elif (
                    marker["status"] == fixture.STATUS_SYNCED
                    and marker_id not in drifted_seen
                ):
                    drifted.append(marker_id)
                    drifted_seen.add(marker_id)

        for conflict in data["conflicts"]:
            if conflict["requirement_id"] not in req_set:
                missing.add(conflict["requirement_id"])

        stale_markers = sorted(
            m["id"] for m in data["markers"] if m["status"] == fixture.STATUS_STALE
        )
        missing_markers = sorted(
            m["id"] for m in data["markers"] if m["status"] == fixture.STATUS_MISSING
        )
        conflicts = [
            copy.deepcopy(c)
            for c in data["conflicts"]
            if c.get("resolution") == fixture.RESOLUTION_NEEDS_CONFIRMATION
        ]

        text_marker_conflicts = _detect_text_marker_conflicts(
            [line.rstrip() for line in self._document.splitlines()]
        )

        return {
            "requirements": req_ids,
            "drifted_markers": sorted(drifted),
            "stale_markers": stale_markers,
            "missing_markers": missing_markers,
            "conflicts": conflicts,
            "missing_relations": sorted(missing),
            "text_marker_conflicts": text_marker_conflicts,
        }
