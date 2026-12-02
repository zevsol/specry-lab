"""以固定顺序播放一个或全部 UX 形态，并生成同情境对照摘要。"""

from __future__ import annotations

import argparse
import json
from typing import Any, Dict, List, Optional, Sequence, Tuple

import background_guard
import canvas_flow
import cli_flow
import dialogue
import scenario

FORM_ORDER = ("dialogue", "cli", "canvas", "background")
FORM_LABELS = {
    "dialogue": "对话分诊",
    "cli": "CLI 开发者流",
    "canvas": "全局节点画布",
    "background": "隐形后台护栏",
}

_FORM_SPECS = {
    "dialogue": (dialogue, "turns", "turn", "speaker"),
    "cli": (cli_flow, "steps", "step", "actor"),
    "canvas": (canvas_flow, "events", "event", "actor"),
    "background": (background_guard, "events", "event", "actor"),
}


def _selected_forms(form: Optional[str]) -> Tuple[str, ...]:
    if form is None:
        return FORM_ORDER
    if form not in _FORM_SPECS:
        choices = "、".join(FORM_ORDER)
        raise ValueError(f"未知 UX 形态：{form}；可选：{choices}")
    return (form,)


def _uncertain_ids(session: Dict[str, Any], records: Sequence[Dict[str, Any]]) -> List[str]:
    uncertain: List[str] = []
    for container in (session, *records):
        for risk_id in container.get("uncertain", []):
            if risk_id not in uncertain:
                uncertain.append(risk_id)
    return uncertain


def _comparison(form: str, session: Dict[str, Any]) -> Dict[str, Any]:
    _, records_key, _, actor_key = _FORM_SPECS[form]
    records = session[records_key]
    return {
        "user_actions": [
            dict(record) for record in records if record[actor_key] == "user"
        ],
        "system_feedback": [
            dict(record) for record in records if record[actor_key] == "system"
        ],
        "resolution": session["resolution"],
        "uncertain": _uncertain_ids(session, records),
        "end_state": session["end_state"],
    }


def run(
    form: Optional[str] = None,
    bundle: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """播放指定形态；缺省播放全部形态，并向每个脚本传入同一情境对象。"""
    selected = _selected_forms(form)
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    sessions = {
        name: _FORM_SPECS[name][0].run(bundle)
        for name in selected
    }
    return {
        "version": bundle["version"],
        "requirement_id": bundle["requirement"].id,
        "forms": list(selected),
        "sessions": sessions,
        "comparison": {
            name: _comparison(name, sessions[name])
            for name in selected
        },
    }


def _record_line(form: str, record: Dict[str, Any]) -> str:
    _, _, sequence_key, actor_key = _FORM_SPECS[form]
    role = "用户动作" if record[actor_key] == "user" else "系统反馈"
    detail = record.get("text")
    if "command" in record:
        detail = f"$ {record['command']}"
    elif detail is None:
        detail = json.dumps(
            {
                key: value
                for key, value in record.items()
                if key not in (sequence_key, actor_key, "kind")
            },
            sort_keys=True,
            ensure_ascii=False,
        )
    return (
        f"[{role} {record[sequence_key]} {record['kind']}] {detail}"
    )


def _record_names(form: str, records: Sequence[Dict[str, Any]]) -> str:
    _, _, sequence_key, _ = _FORM_SPECS[form]
    return ", ".join(
        f"{record[sequence_key]}:{record['kind']}" for record in records
    ) or "无"


def render_text(
    form: Optional[str] = None,
    bundle: Optional[Dict[str, Any]] = None,
) -> str:
    """输出完整播放轨迹，并在末尾并列展示可复核的对照摘要。"""
    playback = run(form, bundle)
    lines = [
        (
            f"共同情境：{playback['requirement_id']} "
            f"(version={playback['version']})"
        )
    ]
    for name in playback["forms"]:
        _, records_key, _, _ = _FORM_SPECS[name]
        lines.extend(["", f"===== {FORM_LABELS[name]} ({name}) ====="])
        lines.extend(
            _record_line(name, record)
            for record in playback["sessions"][name][records_key]
        )

    lines.extend(["", "===== 同情境对照摘要 ====="])
    for name in playback["forms"]:
        comparison = playback["comparison"][name]
        uncertain = ", ".join(comparison["uncertain"]) or "无"
        lines.append(
            f"{name} | "
            f"用户动作={_record_names(name, comparison['user_actions'])} | "
            f"系统反馈={_record_names(name, comparison['system_feedback'])} | "
            f"确认结果={comparison['resolution']} | "
            f"不确定状态={uncertain} | "
            f"结束状态={comparison['end_state']}"
        )
    return "\n".join(lines)


def serialize(
    form: Optional[str] = None,
    bundle: Optional[Dict[str, Any]] = None,
) -> str:
    return json.dumps(run(form, bundle), sort_keys=True, ensure_ascii=False)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="播放同一 Mock 情境的单一 UX 形态或固定顺序的四形态对照。"
    )
    parser.add_argument(
        "form",
        nargs="?",
        choices=FORM_ORDER,
        help="缺省时依次播放 dialogue、cli、canvas、background",
    )
    args = parser.parse_args(argv)
    print(render_text(args.form))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
