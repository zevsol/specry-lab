"""对话分诊形态的确定性会话脚本：逐轮呈现信息、选择项、确认动作与结束状态。

本脚本把共同 Mock 情境重放为一段"系统—用户"交替的对话轨迹：系统逐轮抛出需求信息、
关联节点、解释选项与需确认的影响，用户以本地预置选择（OPT-B 即时面板）作答并确认，
最后给出结束状态。全部为确定性、无网络、无随机数的纯文本/JSON 记录，不构建真实对话
界面，也不调用 LLM。

这里的轮次结构、措辞与"用户最终选择 OPT-B"都是**可替换假设**：只用于观察对话形态在
哪些点需要用户拍板、反馈如何逐轮呈现，不构成 Specry 的真实对话流程或产品决定。
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import scenario

# 说话角色：system 模拟系统，user 模拟本地预置用户。
ROLE_SYSTEM = "system"
ROLE_USER = "user"

# 轮次类型词汇：对话轨迹的窄子集，覆盖信息呈现、选择、确认与结束。
TURN_GREETING = "greeting"
TURN_REQUIREMENT = "requirement"
TURN_NODES = "nodes"
TURN_OPTIONS = "options"
TURN_CHOICE = "choice"
TURN_CONFIRM_REQUEST = "confirm_request"
TURN_CONFIRM = "confirm"
TURN_FEEDBACK = "feedback"
TURN_SUMMARY = "summary"
TURN_END = "end"

# 确认决策与结束状态：拒绝会停止，取消会等待，缺失回答会请求补充信息。
DECISION_CONFIRMED = "confirmed"
DECISION_REJECTED = "rejected"
DECISION_CANCELLED = "cancelled"
DECISION_MISSING = "missing"
END_STATE_CONFIRMED = "confirmed"
END_STATE_STOPPED = "stopped"
END_STATE_WAITING = "waiting"
END_STATE_NEEDS_INFO = "needs_info"

FEEDBACK_STOP = "stop"
FEEDBACK_WAIT = "wait"
FEEDBACK_REQUEST_INFO = "request_info"

# 本地预置选择：脚本不等待真人输入，固定选择 OPT-B（即时面板）以走通"选择→确认"分支。
PRESET_CHOICE_ID = "OPT-B"

_DECISION_END_STATES = {
    DECISION_CONFIRMED: END_STATE_CONFIRMED,
    DECISION_REJECTED: END_STATE_STOPPED,
    DECISION_CANCELLED: END_STATE_WAITING,
    DECISION_MISSING: END_STATE_NEEDS_INFO,
}


def _end_state_for(decision: str) -> str:
    try:
        return _DECISION_END_STATES[decision]
    except KeyError as exc:
        raise ValueError(f"未知确认决策：{decision}") from exc


def build_turns(
    bundle: Optional[Dict[str, Any]] = None,
    decision: str = DECISION_CONFIRMED,
) -> List[Dict[str, Any]]:
    """把共同情境重放为有序对话轮次，顺序固定，重复调用得到相同轨迹。"""
    _end_state_for(decision)
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    requirement = bundle["requirement"]
    options = bundle["interpretation_options"]
    confirmation = bundle["confirmation_branch"]
    nodes = bundle["related_nodes"]
    risk = bundle["risk_signal"]

    chosen = next(option for option in options if option.id == PRESET_CHOICE_ID)
    stale_ids = [node.id for node in nodes if node.status == scenario.NODE_STATUS_STALE]
    missing_ids = [
        node.id for node in nodes if node.status == scenario.NODE_STATUS_MISSING
    ]

    turns: List[Dict[str, Any]] = []
    turns.append(
        {
            "turn": 1,
            "speaker": ROLE_SYSTEM,
            "kind": TURN_GREETING,
            "text": f"你好，我会逐轮带你确认需求 {requirement.id} 的解释与影响。",
        }
    )
    turns.append(
        {
            "turn": 2,
            "speaker": ROLE_SYSTEM,
            "kind": TURN_REQUIREMENT,
            "requirement_id": requirement.id,
            "title": requirement.title,
            "text": requirement.description,
            "acceptance_criteria": list(requirement.acceptance_criteria),
            "status": requirement.status,
        }
    )
    turns.append(
        {
            "turn": 3,
            "speaker": ROLE_SYSTEM,
            "kind": TURN_NODES,
            "text": (
                f"该需求关联 {len(nodes)} 个节点：{len(stale_ids)} 个界面视图已过期、"
                f"{len(missing_ids)} 个测试缺失。"
            ),
            "nodes": [
                {"id": node.id, "label": node.label, "kind": node.kind,
                 "status": node.status}
                for node in nodes
            ],
        }
    )
    turns.append(
        {
            "turn": 4,
            "speaker": ROLE_SYSTEM,
            "kind": TURN_OPTIONS,
            "text": "该需求存在两种解释，请选择其一。",
            "options": [
                {"id": option.id, "label": option.label,
                 "rationale": option.rationale}
                for option in options
            ],
        }
    )
    turns.append(
        {
            "turn": 5,
            "speaker": ROLE_USER,
            "kind": TURN_CHOICE,
            "selected_option_id": chosen.id,
            "text": f"选择 {chosen.id}：{chosen.label}",
        }
    )
    turns.append(
        {
            "turn": 6,
            "speaker": ROLE_SYSTEM,
            "kind": TURN_CONFIRM_REQUEST,
            "confirmation_id": confirmation.id,
            "text": confirmation.summary,
            "affected_node_ids": list(confirmation.affected_node_ids),
            "prompt": "是否确认采纳该解释及其影响？",
        }
    )
    if decision == DECISION_MISSING:
        turns.append(
            {
                "turn": 7,
                "speaker": ROLE_SYSTEM,
                "kind": TURN_FEEDBACK,
                "feedback_kind": FEEDBACK_REQUEST_INFO,
                "confirmation_id": confirmation.id,
                "text": "未收到确认回答，请补充“确认”“拒绝”或“取消”；回答前不登记影响。",
            }
        )
        turns.append(
            {
                "turn": 8,
                "speaker": ROLE_SYSTEM,
                "kind": TURN_END,
                "end_state": END_STATE_NEEDS_INFO,
                "text": "对话等待补充信息：尚未收到确认回答，未采纳解释或登记影响。",
            }
        )
        return turns

    decision_texts = {
        DECISION_CONFIRMED: "确认",
        DECISION_REJECTED: "拒绝",
        DECISION_CANCELLED: "取消",
    }
    turns.append(
        {
            "turn": 7,
            "speaker": ROLE_USER,
            "kind": TURN_CONFIRM,
            "confirmation_id": confirmation.id,
            "decision": decision,
            "text": decision_texts[decision],
        }
    )
    if decision == DECISION_CONFIRMED:
        turns.append(
            {
                "turn": 8,
                "speaker": ROLE_SYSTEM,
                "kind": TURN_SUMMARY,
                "risk_signal_id": risk.id,
                "text": risk.summary,
                "uncertain": [risk.id],
                "suggested_actions": list(risk.suggested_actions),
            }
        )
        turns.append(
            {
                "turn": 9,
                "speaker": ROLE_SYSTEM,
                "kind": TURN_END,
                "end_state": END_STATE_CONFIRMED,
                "text": (
                    f"对话结束：已确认采用 {chosen.id}（{chosen.label}），影响已登记；"
                    f"风险信号 {risk.id} 仍需人工复核。"
                ),
            }
        )
        return turns

    if decision == DECISION_REJECTED:
        feedback_kind = FEEDBACK_STOP
        feedback_text = "已拒绝确认：停止本次对话，不采纳解释或登记影响。"
        end_text = "对话停止：确认被拒绝，未采纳解释或登记影响。"
    else:
        feedback_kind = FEEDBACK_WAIT
        feedback_text = "已取消确认：保留当前选择并等待后续操作，不登记影响。"
        end_text = "对话等待：本次确认已取消，可稍后重新确认。"
    turns.append(
        {
            "turn": 8,
            "speaker": ROLE_SYSTEM,
            "kind": TURN_FEEDBACK,
            "feedback_kind": feedback_kind,
            "confirmation_id": confirmation.id,
            "text": feedback_text,
        }
    )
    turns.append(
        {
            "turn": 9,
            "speaker": ROLE_SYSTEM,
            "kind": TURN_END,
            "end_state": _end_state_for(decision),
            "text": end_text,
        }
    )
    return turns


def run(
    bundle: Optional[Dict[str, Any]] = None,
    decision: str = DECISION_CONFIRMED,
) -> Dict[str, Any]:
    """播放对话，返回指定确认决策的轮次轨迹、反馈与结束状态。"""
    end_state = _end_state_for(decision)
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    requirement = bundle["requirement"]
    confirmation = bundle["confirmation_branch"]
    chosen = next(
        option for option in bundle["interpretation_options"]
        if option.id == PRESET_CHOICE_ID
    )
    return {
        "version": scenario.SCENARIO_VERSION,
        "requirement_id": requirement.id,
        "chosen_option_id": chosen.id,
        "confirmation_id": confirmation.id,
        "resolution": decision,
        "end_state": end_state,
        "turns": build_turns(bundle, decision),
    }


def serialize(
    bundle: Optional[Dict[str, Any]] = None,
    decision: str = DECISION_CONFIRMED,
) -> str:
    """把会话摘要序列化为稳定 JSON，重复调用得到相同字节。"""
    return json.dumps(run(bundle, decision), sort_keys=True, ensure_ascii=False)


def _turn_by_kind(turns: List[Dict[str, Any]], kind: str) -> Dict[str, Any]:
    return next(turn for turn in turns if turn["kind"] == kind)


def cross_check(bundle: Optional[Dict[str, Any]] = None) -> Dict[str, bool]:
    """对照共同情境：逐项校验对话轨迹呈现的实体与场景实体一致，返回布尔结果字典。

    每个键都是一条可独立复核的一致性命中：版本、需求 id、选项集合、被选选项、确认
    分支、关联节点与风险信号都必须来自同一份 ``scenario``，确保对话没有编造输入。
    """
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    session = run(bundle)
    turns = session["turns"]

    requirement = bundle["requirement"]
    options = bundle["interpretation_options"]
    confirmation = bundle["confirmation_branch"]
    nodes = bundle["related_nodes"]
    risk = bundle["risk_signal"]

    option_turn = _turn_by_kind(turns, TURN_OPTIONS)
    node_turn = _turn_by_kind(turns, TURN_NODES)
    choice_turn = _turn_by_kind(turns, TURN_CHOICE)
    confirm_turn = _turn_by_kind(turns, TURN_CONFIRM)
    summary_turn = _turn_by_kind(turns, TURN_SUMMARY)
    end_turn = _turn_by_kind(turns, TURN_END)

    presented_option_ids = {option["id"] for option in option_turn["options"]}
    presented_node_ids = {node["id"] for node in node_turn["nodes"]}

    return {
        "version_matches": session["version"] == scenario.SCENARIO_VERSION,
        "requirement_id_matches": session["requirement_id"] == requirement.id,
        "presented_options_match": presented_option_ids == {o.id for o in options},
        "chosen_option_presented": session["chosen_option_id"] in presented_option_ids,
        "choice_matches_preset": choice_turn["selected_option_id"] == PRESET_CHOICE_ID,
        "confirmation_id_matches": session["confirmation_id"] == confirmation.id,
        "confirm_turn_matches": confirm_turn["confirmation_id"] == confirmation.id,
        "presented_nodes_match": presented_node_ids == {n.id for n in nodes},
        "risk_id_matches": summary_turn["risk_signal_id"] == risk.id,
        "end_state_marks_resolution": end_turn["end_state"] == END_STATE_CONFIRMED,
    }
