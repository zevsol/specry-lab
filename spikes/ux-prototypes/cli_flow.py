"""以确定性纯文本模拟 CLI 摘要、命令、变更预览与人工确认。"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import scenario

ACTOR_SYSTEM = "system"
ACTOR_USER = "user"

STEP_COMMAND = "command"
STEP_SUMMARY = "summary"
STEP_RELATIONSHIPS = "relationships"
STEP_SELECTION = "selection"
STEP_CHANGE_PREVIEW = "change_preview"
STEP_CONFIRMATION_PROMPT = "confirmation_prompt"
STEP_CONFIRMATION = "confirmation"
STEP_END = "end"

DECISION_CONFIRMED = "confirmed"
END_STATE_CONFIRMED = "confirmed"
PRESET_OPTION_ID = "OPT-B"


def build_steps(bundle: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    requirement = bundle["requirement"]
    options = bundle["interpretation_options"]
    confirmation = bundle["confirmation_branch"]
    nodes = bundle["related_nodes"]
    risk = bundle["risk_signal"]
    chosen = next(option for option in options if option.id == PRESET_OPTION_ID)
    nodes_by_id = {node.id: node for node in nodes}
    preview_nodes = [nodes_by_id[node_id] for node_id in confirmation.affected_node_ids]

    summary_text = "\n".join(
        [
            f"[摘要] {requirement.id}：{requirement.title}",
            requirement.description,
            "验收标准：" + "；".join(requirement.acceptance_criteria),
            "解释选项："
            + "；".join(f"{option.id} {option.label}" for option in options),
        ]
    )
    relationships_text = "\n".join(
        [f"[关系] {requirement.id} 关联 {len(nodes)} 个节点："]
        + [
            f"- {node.id} [{node.kind}/{node.status}] {node.label} "
            f"({node.relationship})"
            for node in nodes
        ]
    )
    preview_text = "\n".join(
        [
            f"[变更预览] {confirmation.summary}",
            f"采用 {chosen.id}（{chosen.label}）后的模拟影响；仅预览，不执行修改：",
        ]
        + [
            f"~ {node.id} [{node.status}] {node.label}：{node.relationship} 关系待确认"
            for node in preview_nodes
        ]
        + [f"[不确定] {risk.id}：{risk.summary}"]
    )

    return [
        {
            "step": 1,
            "actor": ACTOR_USER,
            "kind": STEP_COMMAND,
            "command": f"specry summary {requirement.id}",
            "text": f"查询需求 {requirement.id} 的摘要",
        },
        {
            "step": 2,
            "actor": ACTOR_SYSTEM,
            "kind": STEP_SUMMARY,
            "requirement_id": requirement.id,
            "title": requirement.title,
            "description": requirement.description,
            "acceptance_criteria": list(requirement.acceptance_criteria),
            "option_ids": [option.id for option in options],
            "text": summary_text,
        },
        {
            "step": 3,
            "actor": ACTOR_USER,
            "kind": STEP_COMMAND,
            "command": f"specry relationships {requirement.id}",
            "text": f"查询需求 {requirement.id} 的共同关系输入",
        },
        {
            "step": 4,
            "actor": ACTOR_SYSTEM,
            "kind": STEP_RELATIONSHIPS,
            "nodes": [
                {
                    "id": node.id,
                    "label": node.label,
                    "kind": node.kind,
                    "relationship": node.relationship,
                    "status": node.status,
                }
                for node in nodes
            ],
            "text": relationships_text,
        },
        {
            "step": 5,
            "actor": ACTOR_USER,
            "kind": STEP_COMMAND,
            "command": f"specry select {requirement.id} {chosen.id}",
            "text": f"选择 {chosen.id}：{chosen.label}",
            "selected_option_id": chosen.id,
        },
        {
            "step": 6,
            "actor": ACTOR_SYSTEM,
            "kind": STEP_SELECTION,
            "selected_option_id": chosen.id,
            "rationale": chosen.rationale,
            "affected_node_ids": list(chosen.affected_node_ids),
            "text": f"已选择 {chosen.id}（{chosen.label}）：{chosen.rationale}",
        },
        {
            "step": 7,
            "actor": ACTOR_USER,
            "kind": STEP_COMMAND,
            "command": f"specry preview {confirmation.id}",
            "text": "预览人工确认前的影响，不执行修改",
        },
        {
            "step": 8,
            "actor": ACTOR_SYSTEM,
            "kind": STEP_CHANGE_PREVIEW,
            "confirmation_id": confirmation.id,
            "summary": confirmation.summary,
            "affected_node_ids": list(confirmation.affected_node_ids),
            "changes": [
                {
                    "node_id": node.id,
                    "label": node.label,
                    "relationship": node.relationship,
                    "status": node.status,
                    "simulated_change": "pending_confirmation",
                }
                for node in preview_nodes
            ],
            "risk_signal_id": risk.id,
            "uncertain": [risk.id],
            "text": preview_text,
        },
        {
            "step": 9,
            "actor": ACTOR_SYSTEM,
            "kind": STEP_CONFIRMATION_PROMPT,
            "confirmation_id": confirmation.id,
            "text": (
                f"[人工确认] 是否确认登记 {confirmation.id} 的上述影响？"
                "确认前不会执行修改。"
            ),
        },
        {
            "step": 10,
            "actor": ACTOR_USER,
            "kind": STEP_CONFIRMATION,
            "confirmation_id": confirmation.id,
            "decision": DECISION_CONFIRMED,
            "command": f"specry confirm {confirmation.id} --yes",
            "text": "人工确认登记预览中的影响",
        },
        {
            "step": 11,
            "actor": ACTOR_SYSTEM,
            "kind": STEP_END,
            "end_state": END_STATE_CONFIRMED,
            "text": (
                f"[结束] 已人工确认 {chosen.id}，影响仅登记为模拟结果；"
                f"风险 {risk.id} 仍需人工复核。"
            ),
        },
    ]


def run(bundle: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    return {
        "form": "cli",
        "version": bundle["version"],
        "requirement_id": bundle["requirement"].id,
        "selected_option_id": PRESET_OPTION_ID,
        "confirmation_id": bundle["confirmation_branch"].id,
        "resolution": DECISION_CONFIRMED,
        "end_state": END_STATE_CONFIRMED,
        "steps": build_steps(bundle),
    }


def render_text(bundle: Optional[Dict[str, Any]] = None) -> str:
    return "\n".join(
        f"$ {step['command']}" if step["actor"] == ACTOR_USER else step["text"]
        for step in build_steps(bundle)
    )


def serialize(bundle: Optional[Dict[str, Any]] = None) -> str:
    return json.dumps(run(bundle), sort_keys=True, ensure_ascii=False)


def _step_by_kind(steps: List[Dict[str, Any]], kind: str) -> Dict[str, Any]:
    return next(step for step in steps if step["kind"] == kind)


def cross_check(bundle: Optional[Dict[str, Any]] = None) -> Dict[str, bool]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    session = run(bundle)
    steps = session["steps"]
    requirement = bundle["requirement"]
    options = bundle["interpretation_options"]
    confirmation = bundle["confirmation_branch"]
    nodes = bundle["related_nodes"]
    risk = bundle["risk_signal"]
    summary = _step_by_kind(steps, STEP_SUMMARY)
    relationships = _step_by_kind(steps, STEP_RELATIONSHIPS)
    selection = _step_by_kind(steps, STEP_SELECTION)
    preview = _step_by_kind(steps, STEP_CHANGE_PREVIEW)
    confirmation_step = _step_by_kind(steps, STEP_CONFIRMATION)

    return {
        "version_matches": session["version"] == scenario.SCENARIO_VERSION,
        "summary_matches_requirement": (
            summary["requirement_id"] == requirement.id
            and summary["description"] == requirement.description
        ),
        "options_match": summary["option_ids"] == [option.id for option in options],
        "relationships_match": [node["id"] for node in relationships["nodes"]]
        == [node.id for node in nodes],
        "selection_matches": selection["selected_option_id"] == PRESET_OPTION_ID,
        "preview_matches_confirmation": (
            preview["confirmation_id"] == confirmation.id
            and preview["affected_node_ids"] == list(confirmation.affected_node_ids)
        ),
        "preview_nodes_match": [change["node_id"] for change in preview["changes"]]
        == list(confirmation.affected_node_ids),
        "risk_matches": preview["risk_signal_id"] == risk.id,
        "human_confirmation_matches": (
            confirmation_step["actor"] == ACTOR_USER
            and confirmation_step["decision"] == DECISION_CONFIRMED
        ),
        "end_state_matches": session["end_state"] == END_STATE_CONFIRMED,
    }
