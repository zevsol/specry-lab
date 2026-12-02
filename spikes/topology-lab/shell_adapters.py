"""外部壳子接入探针：四类常见调用形状的纯 Mock 适配。

Specry 的「外部产品壳子」尚未确定。本模块用**少量纯函数**模拟四类常见调用形状——
命令请求/响应、逐轮对话、图节点选择、IDE 检查事件——并显式记录每类壳子为把外部
消息转换成内部能力调用、再把结果转回外部响应所需的**转换点**。它们是成本探针，
可增删，**不是**产品形态清单，也不构成 Specry 已确认的壳子接口。

所有适配器共享同一个可注入的内部能力 :func:`analyze_fragment`（与 ``fixtures.py``
的动作词汇语义等价的最小实现），因此四类壳子消费同一输入、产出可对照的语义结果；
转换点差异只反映「接入外部壳子」这一步的形状差异，不反映内部能力本身的变化。

本模块不访问网络、不调用 LLM 或付费 API：所有数据在内存中确定性构造，没有 I/O、
随机数或时间依赖。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Tuple

# 内部能力：消费一段代码片段，产出归一化、分类、摘要、测试建议与错误。
Core = Callable[[str], Dict[str, object]]


def analyze_fragment(raw: str) -> Dict[str, object]:
    """内部能力的最小实现，语义与 fixtures.py 的动作词汇等价（可替换假设）。

    始终返回含 ``error`` 键的字典；成功时 ``error`` 为空字符串，失败时为可读
    中文原因。四类壳子适配器都把这段能力当作唯一的内部核心来包装。
    """
    normalized = str(raw).strip()
    if normalized.startswith("def "):
        kind = "function"
    elif normalized.startswith("class "):
        kind = "class"
    else:
        kind = "unknown"
    summary = f"{kind} 片段，共 {len(normalized)} 字符"
    tests = [] if kind == "unknown" else [f"test_{kind}_happy_path"]
    if not normalized:
        error = "空输入：无法解析"
    elif kind == "unknown":
        error = "未知片段：无法生成建议"
    else:
        error = ""
    return {
        "normalized": normalized,
        "fragment_kind": kind,
        "summary": summary,
        "tests": tests,
        "error": error,
    }


@dataclass(frozen=True)
class AdapterResult:
    """一次壳子适配的结果：壳子类型、成功与否、壳子原生响应与所用转换点。

    ``conversion_points`` 记录该壳子为了完成「外部消息 → 内部调用 → 外部响应」
    需要经过的转换点（固定按形状声明，不随成功/失败路径改变），供成本对照。
    """

    shell: str
    ok: bool
    output: Dict[str, object]
    conversion_points: Tuple[str, ...]

    def as_dict(self) -> Dict[str, object]:
        return {
            "shell": self.shell,
            "ok": self.ok,
            "output": dict(self.output),
            "conversion_points": list(self.conversion_points),
        }


# ---- 外部调用形状（可替换假设） ----


@dataclass(frozen=True)
class CommandRequest:
    """命令式壳子的一次请求：命令动词与载荷文本。"""

    command: str
    payload: str

    def as_dict(self) -> Dict[str, object]:
        return {"command": self.command, "payload": self.payload}


@dataclass(frozen=True)
class DialogueTurn:
    """对话中的一轮：角色（user / assistant）与文本。"""

    role: str
    text: str

    def as_dict(self) -> Dict[str, object]:
        return {"role": self.role, "text": self.text}


@dataclass(frozen=True)
class NodeSelection:
    """图壳子的一次节点选择：节点 id 与选中节点携带的载荷文本。"""

    node_id: str
    payload: str

    def as_dict(self) -> Dict[str, object]:
        return {"node_id": self.node_id, "payload": self.payload}


@dataclass(frozen=True)
class IdeEvent:
    """IDE 壳子的一条检查事件：事件类型、文档 URI 与文档文本。"""

    event_type: str
    uri: str
    text: str

    def as_dict(self) -> Dict[str, object]:
        return {"event_type": self.event_type, "uri": self.uri, "text": self.text}


# ---- 每类壳子的转换点（固定形状成本，用于对照，非产品清单） ----

COMMAND_CONVERSION_POINTS = (
    "parse_request",  # 拆解请求信封为命令与载荷
    "resolve_command",  # 校验命令动词是否可识别
    "invoke_core",  # 以载荷调用内部能力
    "wrap_response",  # 把内部结果包成响应信封
)

DIALOGUE_CONVERSION_POINTS = (
    "append_user_turn",  # 追加用户轮次到会话
    "aggregate_turns",  # 聚合多轮用户输入为单一上下文
    "invoke_core",  # 以聚合上下文调用内部能力
    "render_reply",  # 把内部结果渲染为助手回复
    "append_reply",  # 追加助手轮次回会话历史
)

NODE_CONVERSION_POINTS = (
    "resolve_node",  # 解析选中的图节点
    "map_node_to_verb",  # 节点映射到内部动词（依赖注册表）
    "extract_payload",  # 提取选中节点携带的载荷
    "invoke_core",  # 以载荷调用内部能力
    "render_node_result",  # 渲染节点输出
)

IDE_CONVERSION_POINTS = (
    "parse_envelope",  # 解析事件信封（类型 / URI / 文本）
    "dispatch_event",  # 按事件类型分派
    "sync_document",  # 同步文档文本（跨事件累积）
    "invoke_core",  # 以文档文本调用内部能力
    "map_diagnostics",  # 映射到带位置的诊断
)

CONVERSION_POINTS: Dict[str, Tuple[str, ...]] = {
    "command": COMMAND_CONVERSION_POINTS,
    "dialogue": DIALOGUE_CONVERSION_POINTS,
    "node": NODE_CONVERSION_POINTS,
    "ide": IDE_CONVERSION_POINTS,
}


# ---- 命令请求/响应适配 ----

COMMAND_VERBS = ("analyze",)


def adapt_command(request: CommandRequest, core: Core = analyze_fragment) -> AdapterResult:
    """把一次命令请求适配成内部调用，再把结果包成响应信封。

    无状态、单次往返；失败路径（未知命令）在 ``resolve_command`` 短路，不调用
    内部能力。``conversion_points`` 仍按该形状的固定成本声明。
    """
    if request.command not in COMMAND_VERBS:
        return AdapterResult(
            shell="command",
            ok=False,
            output={"status": "error", "error": f"未知命令：{request.command}"},
            conversion_points=COMMAND_CONVERSION_POINTS,
        )
    result = core(request.payload)
    ok = not result["error"]
    return AdapterResult(
        shell="command",
        ok=ok,
        output={
            "status": "ok" if ok else "error",
            "command": request.command,
            "result": dict(result),
        },
        conversion_points=COMMAND_CONVERSION_POINTS,
    )


# ---- 逐轮对话适配 ----


def adapt_dialogue(
    history: Tuple[DialogueTurn, ...],
    message: str,
    core: Core = analyze_fragment,
) -> AdapterResult:
    """把一轮新用户消息适配进对话，聚合历史用户输入后调用内部能力并回一条助手轮。

    与命令式壳子不同，对话需要维护会话历史：只有 ``role == "user"`` 的轮次参与
    上下文聚合，助手轮次不参与。多轮输入以换行拼接为单一上下文（toy 级假设）。
    """
    turns = list(history)
    turns.append(DialogueTurn(role="user", text=message))
    user_texts = [turn.text for turn in turns if turn.role == "user"]
    aggregated = "\n".join(user_texts)
    result = core(aggregated)
    ok = not result["error"]
    reply = "已分析该片段。" if ok else str(result["error"])
    turns.append(DialogueTurn(role="assistant", text=reply))
    return AdapterResult(
        shell="dialogue",
        ok=ok,
        output={
            "turns": [turn.as_dict() for turn in turns],
            "reply": reply,
            "result": dict(result),
        },
        conversion_points=DIALOGUE_CONVERSION_POINTS,
    )


# ---- 图节点选择适配 ----

# 节点 id → 内部动词的注册表（可替换假设）；维护该表是图壳子的显式接入成本。
NODE_VERBS: Dict[str, str] = {
    "node.analyze": "analyze",
    "node.inspect": "inspect",
}


def adapt_node_selection(
    selection: NodeSelection,
    core: Core = analyze_fragment,
) -> AdapterResult:
    """把一次图节点选择适配成内部调用：先解析节点，再经注册表映射到内部动词。

    ``inspect`` 动词仅回显节点元数据、不调用内部能力，用于展示 node→verb 映射后的
    分派；未知节点在 ``map_node_to_verb`` 短路为错误。
    """
    verb = NODE_VERBS.get(selection.node_id)
    if verb is None:
        return AdapterResult(
            shell="node",
            ok=False,
            output={"status": "error", "error": f"未知节点：{selection.node_id}"},
            conversion_points=NODE_CONVERSION_POINTS,
        )
    if verb == "analyze":
        result = core(selection.payload)
        ok = not result["error"]
        return AdapterResult(
            shell="node",
            ok=ok,
            output={
                "status": "ok" if ok else "error",
                "node": selection.node_id,
                "verb": verb,
                "result": dict(result),
            },
            conversion_points=NODE_CONVERSION_POINTS,
        )
    return AdapterResult(
        shell="node",
        ok=True,
        output={
            "status": "ok",
            "node": selection.node_id,
            "verb": verb,
            "payload": selection.payload,
        },
        conversion_points=NODE_CONVERSION_POINTS,
    )


# ---- IDE 检查事件适配 ----

IDE_EVENT_TYPES = ("textDocument/didOpen", "textDocument/didChange", "workspace/check")


def _full_range(text: str) -> Dict[str, object]:
    """把整篇文档映射为一条覆盖全文的 toy 诊断位置（LSP 风格，非产品语义）。"""
    lines = text.splitlines() or [""]
    return {
        "start": {"line": 0, "character": 0},
        "end": {"line": len(lines) - 1, "character": len(lines[-1])},
    }


def adapt_ide_event(event: IdeEvent, core: Core = analyze_fragment) -> AdapterResult:
    """把一条 IDE 事件适配成内部调用，并把结果映射为带位置的诊断。

    ``didOpen`` / ``didChange`` 只同步文档文本、不产出诊断；``workspace/check``
    触发内部能力并把成功/失败映射为 info / error 诊断。未知事件短路为错误。
    """
    if event.event_type not in IDE_EVENT_TYPES:
        return AdapterResult(
            shell="ide",
            ok=False,
            output={
                "uri": event.uri,
                "diagnostics": [],
                "error": f"未知事件：{event.event_type}",
            },
            conversion_points=IDE_CONVERSION_POINTS,
        )
    if event.event_type == "workspace/check":
        result = core(event.text)
        ok = not result["error"]
        if ok:
            diagnostics = [
                {
                    "severity": "info",
                    "message": f"{result['fragment_kind']} 片段：{result['summary']}",
                    "range": _full_range(event.text),
                }
            ]
        else:
            diagnostics = [
                {
                    "severity": "error",
                    "message": str(result["error"]),
                    "range": _full_range(event.text),
                }
            ]
        return AdapterResult(
            shell="ide",
            ok=ok,
            output={
                "uri": event.uri,
                "diagnostics": diagnostics,
                "result": dict(result),
            },
            conversion_points=IDE_CONVERSION_POINTS,
        )
    return AdapterResult(
        shell="ide",
        ok=True,
        output={"uri": event.uri, "diagnostics": []},
        conversion_points=IDE_CONVERSION_POINTS,
    )


# ---- 转换点对照 ----


def compare_conversion_points() -> Dict[str, object]:
    """汇总四类壳子的转换点与数量，供成本对照（不推断生产复杂度）。"""
    return {
        shell: {"points": list(points), "count": len(points)}
        for shell, points in CONVERSION_POINTS.items()
    }
