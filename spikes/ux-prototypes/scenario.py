"""四种 UX 形态原型的共同 Mock 情境：需求、解释选项、需确认影响、关联节点与风险信号。

这里的实体数量、字段名与"提示/静默/待确认"标记全部是**可替换假设**，仅用于让对话、
CLI、画布与后台护栏四种脚本拥有同一输入输出以便横向对照，**不构成** Specry 已确认的
需求模型、能力边界或数据模型。禁止从本模块的命名与规模推导生产实体数量或产品形态。

本模块不访问网络、不调用 LLM 或付费 API：所有数据都在内存中确定性构造，没有 I/O、
随机数或时间依赖；序列化固定键顺序，因此重复序列化得到完全相同的字节。
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Dict, Tuple

# 版本标签：用于把这份共同情境基线固定下来，保证四种脚本与测试消费同一版本输入。
SCENARIO_VERSION = "scenario-2026.12.02"

# 关联节点类型词汇：需求 / 实现 / 测试 / 界面视图。仅为本实验的标签，不是生产分类。
NODE_KIND_REQUIREMENT = "requirement"
NODE_KIND_IMPLEMENTATION = "implementation"
NODE_KIND_TEST = "test"
NODE_KIND_UI = "ui"

# 关联节点状态词汇：同步 / 过期 / 缺失。与 dataflow 实验共用同一套可观测标签。
NODE_STATUS_SYNCED = "synced"
NODE_STATUS_STALE = "stale"
NODE_STATUS_MISSING = "missing"

# 人工确认分支的默认结果：待确认。分支不默默采纳任何一种解释。
CONFIRMATION_NEEDS_DECISION = "needs_decision"


@dataclass(frozen=True)
class MockRequirement:
    """一条 Mock 需求，附带验收标准与版本标签，作为四种形态的共同输入。"""

    id: str
    title: str
    description: str
    acceptance_criteria: Tuple[str, ...]
    status: str
    version: str = SCENARIO_VERSION

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "acceptance_criteria": list(self.acceptance_criteria),
            "status": self.status,
            "version": self.version,
        }


@dataclass(frozen=True)
class InterpretationOption:
    """需求的一种解释选项，携带标签、理由与它会波及的关联节点。

    ``affected_node_ids`` 显式指向关联节点，是"多个合理选项"这一分支与节点/边信息
    之间的可检查关系；不执行任何真实传播。
    """

    id: str
    label: str
    rationale: str
    affected_node_ids: Tuple[str, ...]

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "label": self.label,
            "rationale": self.rationale,
            "affected_node_ids": list(self.affected_node_ids),
        }


@dataclass(frozen=True)
class ConfirmationBranch:
    """一个需要人工确认的影响：采纳某种解释会波及哪些节点。

    ``resolution`` 固定为待决策，表示脚本不替用户拍板；``affected_node_ids`` 描述
    确认后受影响的范围，供 CLI / 画布呈现同一关系信息。
    """

    id: str
    requirement_id: str
    summary: str
    affected_node_ids: Tuple[str, ...]
    resolution: str = CONFIRMATION_NEEDS_DECISION

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "requirement_id": self.requirement_id,
            "summary": self.summary,
            "affected_node_ids": list(self.affected_node_ids),
            "resolution": self.resolution,
        }


@dataclass(frozen=True)
class RelatedNode:
    """一条与需求关联的节点，用 kind 区分类型、relationship 描述关联方向。

    节点只携带实验 ID、类型与状态，不解析也不运行真实代码；``requirement_id`` 指向
    需求，构成画布节点/边可检查的显式关联。
    """

    id: str
    requirement_id: str
    label: str
    kind: str
    relationship: str
    status: str

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "requirement_id": self.requirement_id,
            "label": self.label,
            "kind": self.kind,
            "relationship": self.relationship,
            "status": self.status,
        }


@dataclass(frozen=True)
class RiskSignal:
    """一条应提示人工检查的风险信号，携带触发依据与建议的后续动作。

    ``trigger_basis`` 只描述"为什么被登记为风险"，由显式 Mock 事件驱动而非监听真实
    IDE；``suggested_actions`` 是给后台护栏脚本展示的用户可采取动作。
    """

    id: str
    requirement_id: str
    related_node_ids: Tuple[str, ...]
    severity: str
    summary: str
    trigger_basis: str
    suggested_actions: Tuple[str, ...]

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "requirement_id": self.requirement_id,
            "related_node_ids": list(self.related_node_ids),
            "severity": self.severity,
            "summary": self.summary,
            "trigger_basis": self.trigger_basis,
            "suggested_actions": list(self.suggested_actions),
        }


def build_requirement() -> MockRequirement:
    """返回一条 Mock 需求，作为四种形态的统一比较输入。"""
    return MockRequirement(
        id="REQ-UX-001",
        title="变更提示不得打断当前工作流",
        description=(
            "系统发现需求事实与实现标记脱节时，应提示用户，但不应强制中断正在进行的"
            "编辑操作。"
        ),
        acceptance_criteria=(
            "提示以非阻塞方式呈现",
            "用户可明确选择忽略或稍后处理",
        ),
        status="draft",
    )


def build_interpretation_options() -> Tuple[InterpretationOption, ...]:
    """返回两种解释选项，顺序固定，模拟同一需求存在多个合理解释。

    刻意让两种选项对关联节点产生不同波及：OPT-A 静默汇总只涉及界面视图，OPT-B 即时
    面板还会波及实现标记，供四种脚本观察"用户需要拍板"的分支差异。
    """
    return (
        InterpretationOption(
            id="OPT-A",
            label="静默汇总",
            rationale=(
                "把脱节提示折叠成图标角标，用户主动打开才看到详情，降低打扰。"
            ),
            affected_node_ids=("NODE-CANVAS", "NODE-CLI"),
        ),
        InterpretationOption(
            id="OPT-B",
            label="即时面板",
            rationale=(
                "发现脱节时立即展开面板列出全部过期项，可见性最高但打断感更强。"
            ),
            affected_node_ids=("NODE-IMPL", "NODE-CANVAS", "NODE-CLI"),
        ),
    )


def build_confirmation_branch() -> ConfirmationBranch:
    """返回一个需人工确认的影响：采纳某解释会波及哪些节点，结果保持待决策。"""
    return ConfirmationBranch(
        id="CONFIRM-UX-001",
        requirement_id="REQ-UX-001",
        summary=(
            "若采用即时面板（OPT-B），将影响画布视图的默认展开层级与 CLI 摘要的输出量。"
        ),
        affected_node_ids=("NODE-CANVAS", "NODE-CLI"),
    )


def build_related_nodes() -> Tuple[RelatedNode, ...]:
    """返回与需求关联的节点，顺序固定。

    刻意注入一处不一致：REQ-UX-001 尚未确定解释，但两个界面视图节点已标记为 stale，
    供画布与后台护栏观察这一脱节。
    """
    return (
        RelatedNode(
            id="NODE-IMPL",
            requirement_id="REQ-UX-001",
            label="实现标记生成器",
            kind=NODE_KIND_IMPLEMENTATION,
            relationship="implements",
            status=NODE_STATUS_SYNCED,
        ),
        RelatedNode(
            id="NODE-TEST",
            requirement_id="REQ-UX-001",
            label="回归测试套件",
            kind=NODE_KIND_TEST,
            relationship="tests",
            status=NODE_STATUS_MISSING,
        ),
        RelatedNode(
            id="NODE-CANVAS",
            requirement_id="REQ-UX-001",
            label="节点画布视图",
            kind=NODE_KIND_UI,
            relationship="renders",
            status=NODE_STATUS_STALE,
        ),
        RelatedNode(
            id="NODE-CLI",
            requirement_id="REQ-UX-001",
            label="CLI 摘要视图",
            kind=NODE_KIND_UI,
            relationship="renders",
            status=NODE_STATUS_STALE,
        ),
    )


def build_risk_signal() -> RiskSignal:
    """返回一条风险信号：静默折叠可能让过期提示长期未被察觉，需人工复核。"""
    return RiskSignal(
        id="RISK-UX-001",
        requirement_id="REQ-UX-001",
        related_node_ids=("NODE-CANVAS", "NODE-CLI"),
        severity="warning",
        summary="过期标记的提示被静默折叠后，用户可能长期未察觉需求与实现脱节。",
        trigger_basis=(
            "REQ-UX-001 有两条界面视图节点处于 stale，且解释选项 OPT-A 静默汇总被"
            "候选，提示可见性下降。"
        ),
        suggested_actions=(
            "展开并复核过期节点",
            "改选即时面板或明确忽略该提示",
        ),
    )


def build_scenario_bundle() -> Dict[str, object]:
    """一次性构造需求、解释选项、确认分支、关联节点与风险信号，便于汇总调用。"""
    return {
        "version": SCENARIO_VERSION,
        "requirement": build_requirement(),
        "interpretation_options": build_interpretation_options(),
        "confirmation_branch": build_confirmation_branch(),
        "related_nodes": build_related_nodes(),
        "risk_signal": build_risk_signal(),
    }


def serialize() -> str:
    """把完整情境序列化为稳定字符串，重复调用得到相同字节。"""
    payload = {
        "version": SCENARIO_VERSION,
        "requirement": build_requirement().as_dict(),
        "interpretation_options": [
            option.as_dict() for option in build_interpretation_options()
        ],
        "confirmation_branch": build_confirmation_branch().as_dict(),
        "related_nodes": [node.as_dict() for node in build_related_nodes()],
        "risk_signal": build_risk_signal().as_dict(),
    }
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)
