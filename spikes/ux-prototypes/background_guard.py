"""由显式 Mock 风险事件驱动后台护栏，不监听真实 IDE 或工作区。"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import scenario

FORM_BACKGROUND = "background"
ACTOR_SYSTEM = "system"
ACTOR_USER = "user"

EVENT_RISK_RECEIVED = "mock_risk_event"
EVENT_TRIGGER_CHECK = "trigger_check"
EVENT_PROMPT = "prompt"
EVENT_SILENT = "silent"
EVENT_USER_ACTION = "user_action"
EVENT_FEEDBACK = "feedback"
EVENT_END = "end"

EVENT_SOURCE_EXPLICIT_MOCK = "explicit_mock"
MOCK_EVENT_ID = "MOCK-RISK-EVENT-001"
PRESET_CANDIDATE_OPTION_ID = "OPT-A"

PROMPT_AFTER_CURRENT_EDIT = "after_current_edit"
PROMPT_NOT_SHOWN = "not_shown"

ACTION_REVIEW = "review"
ACTION_DEFER = "defer"
ACTION_IGNORE = "ignore"

END_STATE_REVIEWING = "reviewing"
END_STATE_WAITING = "waiting"
END_STATE_IGNORED = "ignored"

FEEDBACK_REVIEW_OPENED = "review_opened"
FEEDBACK_REMINDER_DEFERRED = "reminder_deferred"
FEEDBACK_RISK_IGNORED = "risk_ignored"

_ACTION_END_STATES = {
    ACTION_REVIEW: END_STATE_REVIEWING,
    ACTION_DEFER: END_STATE_WAITING,
    ACTION_IGNORE: END_STATE_IGNORED,
}
_ACTION_FEEDBACK = {
    ACTION_REVIEW: FEEDBACK_REVIEW_OPENED,
    ACTION_DEFER: FEEDBACK_REMINDER_DEFERRED,
    ACTION_IGNORE: FEEDBACK_RISK_IGNORED,
}


def _end_state_for(action: str) -> str:
    try:
        return _ACTION_END_STATES[action]
    except KeyError as exc:
        raise ValueError(f"未知风险后续动作：{action}") from exc


def build_mock_risk_event(
    bundle: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    risk = bundle["risk_signal"]
    stale_related_ids = [
        node.id
        for node in bundle["related_nodes"]
        if node.id in risk.related_node_ids
        and node.status == scenario.NODE_STATUS_STALE
    ]
    return {
        "id": MOCK_EVENT_ID,
        "source": EVENT_SOURCE_EXPLICIT_MOCK,
        "risk_signal_id": risk.id,
        "requirement_id": risk.requirement_id,
        "candidate_option_id": PRESET_CANDIDATE_OPTION_ID,
        "trigger_basis": risk.trigger_basis,
        "stale_related_node_ids": stale_related_ids,
    }


def build_events(
    bundle: Optional[Dict[str, Any]] = None,
    risk_event: Optional[Dict[str, Any]] = None,
    notify: bool = True,
    user_action: str = ACTION_REVIEW,
) -> List[Dict[str, Any]]:
    end_state = _end_state_for(user_action)
    if bundle is None:
        bundle = scenario.build_scenario_bundle()
    if risk_event is None:
        risk_event = build_mock_risk_event(bundle)

    risk = bundle["risk_signal"]
    confirmation = bundle["confirmation_branch"]
    action_labels = {
        ACTION_REVIEW: risk.suggested_actions[0],
        ACTION_DEFER: "稍后处理",
        ACTION_IGNORE: "明确忽略该提示",
    }
    timing = PROMPT_AFTER_CURRENT_EDIT if notify else PROMPT_NOT_SHOWN
    events = [
        {
            "event": 1,
            "actor": ACTOR_SYSTEM,
            "kind": EVENT_RISK_RECEIVED,
            "mock_event": dict(risk_event),
            "text": "收到调用方显式提供的 Mock 风险事件；未监听真实 IDE。",
        },
        {
            "event": 2,
            "actor": ACTOR_SYSTEM,
            "kind": EVENT_TRIGGER_CHECK,
            "mock_event_id": risk_event["id"],
            "risk_signal_id": risk.id,
            "requirement_id": risk.requirement_id,
            "severity": risk.severity,
            "trigger_basis": risk_event["trigger_basis"],
            "related_node_ids": list(risk.related_node_ids),
            "stale_related_node_ids": list(risk_event["stale_related_node_ids"]),
            "text": risk_event["trigger_basis"],
        },
        {
            "event": 3,
            "actor": ACTOR_SYSTEM,
            "kind": EVENT_PROMPT if notify else EVENT_SILENT,
            "risk_signal_id": risk.id,
            "visible": notify,
            "blocking": False,
            "timing": timing,
            "summary": risk.summary,
            "suggested_actions": list(risk.suggested_actions),
            "text": (
                "当前编辑结束后显示非阻塞风险提示。"
                if notify
                else "保留风险记录但不显示提示，不中断当前编辑。"
            ),
        },
        {
            "event": 4,
            "actor": ACTOR_USER,
            "kind": EVENT_USER_ACTION,
            "risk_signal_id": risk.id,
            "action": user_action,
            "label": action_labels[user_action],
            "text": f"用户后续动作：{action_labels[user_action]}",
        },
        {
            "event": 5,
            "actor": ACTOR_SYSTEM,
            "kind": EVENT_FEEDBACK,
            "feedback_kind": _ACTION_FEEDBACK[user_action],
            "risk_signal_id": risk.id,
            "resolution": confirmation.resolution,
            "uncertain": [risk.id],
            "text": "后续动作已记录；风险与影响仍未由系统替用户确认。",
        },
        {
            "event": 6,
            "actor": ACTOR_SYSTEM,
            "kind": EVENT_END,
            "end_state": end_state,
            "resolution": confirmation.resolution,
            "uncertain": [risk.id],
            "text": "后台护栏模拟结束；未修改需求、节点或用户文件。",
        },
    ]
    return events


def run(
    bundle: Optional[Dict[str, Any]] = None,
    risk_event: Optional[Dict[str, Any]] = None,
    notify: bool = True,
    user_action: str = ACTION_REVIEW,
) -> Dict[str, Any]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()
    if risk_event is None:
        risk_event = build_mock_risk_event(bundle)

    events = build_events(bundle, risk_event, notify, user_action)
    risk = bundle["risk_signal"]
    confirmation = bundle["confirmation_branch"]
    return {
        "form": FORM_BACKGROUND,
        "version": bundle["version"],
        "requirement_id": bundle["requirement"].id,
        "risk_signal_id": risk.id,
        "candidate_option_id": risk_event["candidate_option_id"],
        "trigger_basis": risk_event["trigger_basis"],
        "confirmation_id": confirmation.id,
        "resolution": confirmation.resolution,
        "uncertain": [risk.id],
        "prompted": notify,
        "prompt_timing": (
            PROMPT_AFTER_CURRENT_EDIT if notify else PROMPT_NOT_SHOWN
        ),
        "suggested_actions": list(risk.suggested_actions),
        "user_action": user_action,
        "end_state": events[-1]["end_state"],
        "events": events,
    }


def serialize(
    bundle: Optional[Dict[str, Any]] = None,
    risk_event: Optional[Dict[str, Any]] = None,
    notify: bool = True,
    user_action: str = ACTION_REVIEW,
) -> str:
    return json.dumps(
        run(bundle, risk_event, notify, user_action),
        sort_keys=True,
        ensure_ascii=False,
    )


def simulate_notifications(
    risk_events: Optional[List[Dict[str, Any]]] = None,
    actual_risk_ids: Optional[List[str]] = None,
    notify: bool = True,
) -> Dict[str, Any]:
    """按显式事件模拟提醒；漏报表示实际风险未获得可见提醒。"""
    events = [] if risk_events is None else risk_events
    registered_risk_ids: List[str] = []
    prompted_risk_ids: List[str] = []
    duplicate_risk_ids: List[str] = []

    for risk_event in events:
        risk_id = risk_event["risk_signal_id"]
        if risk_id in registered_risk_ids:
            duplicate_risk_ids.append(risk_id)
            continue
        registered_risk_ids.append(risk_id)
        if notify:
            prompted_risk_ids.append(risk_id)

    if actual_risk_ids is None:
        actual = list(registered_risk_ids)
    else:
        actual = list(dict.fromkeys(actual_risk_ids))

    return {
        "notify": notify,
        "registered_risk_ids": registered_risk_ids,
        "actual_risk_ids": actual,
        "prompted_risk_ids": prompted_risk_ids,
        "duplicate_risk_ids": duplicate_risk_ids,
        "suppressed_duplicate_count": len(duplicate_risk_ids),
        "interruption_count": len(prompted_risk_ids),
        "missed_risk_ids": [
            risk_id for risk_id in actual if risk_id not in prompted_risk_ids
        ],
        "unregistered_risk_ids": [
            risk_id for risk_id in actual if risk_id not in registered_risk_ids
        ],
    }


def compare_notification_modes(
    risk_events: Optional[List[Dict[str, Any]]] = None,
    actual_risk_ids: Optional[List[str]] = None,
) -> Dict[str, Dict[str, Any]]:
    """并列返回静默与可见提醒的打扰和漏报结果，不赋予主观权重。"""
    return {
        "silent": simulate_notifications(risk_events, actual_risk_ids, notify=False),
        "visible": simulate_notifications(risk_events, actual_risk_ids, notify=True),
    }


def cross_check(bundle: Optional[Dict[str, Any]] = None) -> Dict[str, bool]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    risk_event = build_mock_risk_event(bundle)
    session = run(bundle, risk_event)
    risk = bundle["risk_signal"]
    trigger = session["events"][1]
    prompt = session["events"][2]
    action = session["events"][3]
    return {
        "version_matches": session["version"] == bundle["version"],
        "event_is_explicit_mock": (
            risk_event["source"] == EVENT_SOURCE_EXPLICIT_MOCK
        ),
        "trigger_basis_matches": (
            trigger["trigger_basis"] == risk.trigger_basis
            and session["trigger_basis"] == risk.trigger_basis
        ),
        "trigger_nodes_match": (
            trigger["related_node_ids"] == list(risk.related_node_ids)
        ),
        "prompt_is_non_blocking_and_timed": (
            prompt["kind"] == EVENT_PROMPT
            and not prompt["blocking"]
            and prompt["timing"] == PROMPT_AFTER_CURRENT_EDIT
        ),
        "suggested_actions_match": (
            prompt["suggested_actions"] == list(risk.suggested_actions)
        ),
        "user_action_is_explicit": (
            action["actor"] == ACTOR_USER
            and action["action"] == ACTION_REVIEW
        ),
        "confirmation_remains_pending": (
            session["resolution"] == scenario.CONFIRMATION_NEEDS_DECISION
        ),
        "risk_remains_uncertain": session["uncertain"] == [risk.id],
    }
