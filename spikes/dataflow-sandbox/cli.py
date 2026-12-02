"""dataflow-sandbox 本地入口：选择单一事实源，或并列运行全部事实源以横向对照。

本模块是 toy prototype 的命令行入口，复用 ``runner.py`` 的归一化结果：既可按
``--paradigm json_graph|markdown_hybrid|conversation_log`` 只运行一种事实源，也可用
默认的 ``all`` 把三种事实源在同一份 fixture 上并列运行并逐项对照变更轨迹、显式编辑
数、派生视图与漂移可见性。未知方案（未知参数名或未知事实源名）会返回可读错误与非零
退出码，便于脚本化调用。

这里出现的事实源名称、计数口径与状态词汇均为**可替换假设**，仅用于让三种方案拥有
相同输入输出以便比较，不构成 Specry 已确认的事实源形态或生产目录规范。本模块不访问
网络、不调用 LLM 或付费 API，所有输出来自内存对象并使用固定顺序序列化，不依赖服务
或文件持久化。
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Optional, Sequence, TextIO, Tuple

import fixture
import runner

# 与 runner 保持同一份固定事实源顺序，保证并列输出的顺序确定。
PARADIGM_NAMES = runner.PARADIGM_NAMES  # ("json_graph", "markdown_hybrid", "conversation_log")
ALL = "all"
PARADIGM_CHOICES = PARADIGM_NAMES + (ALL,)

EXIT_OK = 0
EXIT_USAGE = 2


class UsageError(Exception):
    """CLI 用法错误，携带面向用户的可读信息（不直接打印，交由调用方处理）。"""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class _Parser(argparse.ArgumentParser):
    """把 argparse 的用法错误转成可捕获的 UsageError，便于测试断言可读错误。"""

    def error(self, message: str) -> None:
        raise UsageError(message)


def build_parser() -> argparse.ArgumentParser:
    """构造 CLI 解析器：``--paradigm`` 选择单一或全部事实源，``--format`` 选输出格式。"""
    parser = _Parser(
        prog="dataflow-sandbox",
        description=(
            "用同一份 Mock 需求运行数据流事实源对照实验："
            "可选择单一事实源，或并列运行全部事实源以横向对照。"
        ),
    )
    parser.add_argument(
        "--paradigm",
        choices=PARADIGM_CHOICES,
        default=ALL,
        help=(
            "要运行的事实源：json_graph / markdown_hybrid / conversation_log，"
            "或 all（默认，并列运行全部）。"
        ),
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="输出格式：text（默认，可读文本）或 json（固定顺序序列化）。",
    )
    return parser


def _paradigms(paradigm: str) -> Tuple[str, ...]:
    """把 CLI 的事实源选择解析为实际要运行的事实源顺序。"""
    if paradigm == ALL:
        return PARADIGM_NAMES
    return (paradigm,)


def build_report(paradigms: Sequence[str]) -> runner.ComparisonReport:
    """用共同 fixture 与变更事件运行给定事实源列表，返回可序列化的对照报告（纯内存、确定性）。"""
    shared_runner = runner.Runner()
    outcomes = tuple(shared_runner.run_paradigm(name) for name in paradigms)
    return runner.ComparisonReport(
        fixture_version=fixture.FIXTURE_VERSION, paradigms=outcomes
    )


def render_text(report: runner.ComparisonReport, paradigms: Sequence[str]) -> str:
    """把对照报告渲染为可读文本，字段按固定顺序输出以保证确定。"""
    lines = [
        f"fixture 版本：{report.fixture_version}",
        f"事实源：{', '.join(paradigms)}",
        "",
    ]
    for outcome in report.paradigms:
        propagation = outcome.propagation
        lines.append(f"[{outcome.paradigm}]")
        lines.append(f"  显式编辑数={outcome.explicit_edit_count}")
        lines.append(f"  传播方式={propagation['mode']}")
        if propagation["propagated"]:
            lines.append(f"  自动传播={list(propagation['propagated'])}")
        if propagation["manual_edits_required"]:
            lines.append(f"  待人工编辑={list(propagation['manual_edits_required'])}")
        lines.append(f"  维护动作数={outcome.maintenance_action_count}")
        state_view = json.dumps(outcome.state_view, ensure_ascii=False, sort_keys=True)
        lines.append(f"  派生视图={state_view}")
        drift_before = json.dumps(
            outcome.drift_before_maintenance, ensure_ascii=False, sort_keys=True
        )
        lines.append(f"  维护前漂移={drift_before}")
        drift_after = json.dumps(
            outcome.drift_after_maintenance, ensure_ascii=False, sort_keys=True
        )
        lines.append(f"  维护后漂移={drift_after}")
    return "\n".join(lines)


def render_json(report: runner.ComparisonReport, paradigms: Sequence[str]) -> str:
    """把对照报告渲染为固定顺序的 JSON 文本。"""
    payload = report.as_dict()
    payload["paradigm_order"] = list(paradigms)
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2)


def run(
    argv: Optional[Sequence[str]] = None,
    stdout: Optional[TextIO] = None,
    stderr: Optional[TextIO] = None,
) -> int:
    """解析参数、运行实验并打印结果，返回进程退出码（0 成功，2 用法错误）。"""
    stdout = sys.stdout if stdout is None else stdout
    stderr = sys.stderr if stderr is None else stderr

    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except UsageError as exc:
        print(f"错误：{exc.message}", file=stderr)
        return EXIT_USAGE

    paradigms = _paradigms(args.paradigm)
    report = build_report(paradigms)
    if args.format == "json":
        output = render_json(report, paradigms)
    else:
        output = render_text(report, paradigms)
    print(output, file=stdout)
    return EXIT_OK


def main(argv: Optional[Sequence[str]] = None) -> int:
    """控制台入口：解析参数、运行实验并打印结果，返回进程退出码。"""
    return run(argv)


if __name__ == "__main__":
    sys.exit(main())
