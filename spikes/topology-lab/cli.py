"""topology-lab 本地入口：选择单一拓扑，或并列运行全部拓扑以横向对照。

本模块是 toy prototype 的命令行入口，复用 ``runner.py`` 的归一化结果：既可按
``--topology pipeline|blackboard|skills`` 只运行一种拓扑，也可用默认的 ``all``
把三种拓扑在同一份 fixture 上并列运行并逐样本对照最终状态、执行顺序与失败结果。
未知选项（未知参数名或未知拓扑名）会返回可读错误与非零退出码，便于脚本化调用。

这里出现的动作名称、顺序与组合方式均为**可替换假设**，仅用于让三种拓扑拥有相同
输入输出以便比较，不构成 Specry 已确认的产品能力目录或生产边界。本模块不访问
网络、不调用 LLM 或付费 API，所有输出来自内存对象并使用固定顺序序列化，不依赖
服务或文件持久化。
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Optional, Sequence, TextIO, Tuple

import fixtures
import runner

# 与 runner 保持同一份固定拓扑顺序，保证并列输出的顺序确定。
TOPOLOGY_NAMES = runner.TOPOLOGY_NAMES  # ("pipeline", "blackboard", "skills")
ALL = "all"
TOPOLOGY_CHOICES = TOPOLOGY_NAMES + (ALL,)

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
    """构造 CLI 解析器：``--topology`` 选择单一或全部拓扑，``--format`` 选输出格式。"""
    parser = _Parser(
        prog="topology-lab",
        description=(
            "用同一份合成需求运行能力组合拓扑实验："
            "可选择单一拓扑，或并列运行全部拓扑以横向对照。"
        ),
    )
    parser.add_argument(
        "--topology",
        choices=TOPOLOGY_CHOICES,
        default=ALL,
        help=(
            "要运行的拓扑：pipeline / blackboard / skills，"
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


def _topologies(topology: str) -> Tuple[str, ...]:
    """把 CLI 的拓扑选择解析为实际要运行的拓扑顺序。"""
    if topology == ALL:
        return TOPOLOGY_NAMES
    return (topology,)


def build_report(
    topologies: Sequence[str],
    samples: Optional[Tuple[fixtures.SampleInput, ...]] = None,
) -> runner.ComparisonReport:
    """用共享样本集运行给定拓扑列表，返回可序列化的对照报告（纯内存、确定性）。"""
    if samples is None:
        samples = fixtures.build_sample_inputs()
    shared_runner = runner.Runner()
    comparisons = tuple(
        runner.SampleComparison(
            sample_key=sample.key,
            raw=sample.raw,
            expected_kind=sample.expected_kind,
            should_fail=sample.should_fail,
            outcomes=tuple(shared_runner.run_outcome(name, sample) for name in topologies),
        )
        for sample in samples
    )
    return runner.ComparisonReport(
        fixture_version=fixtures.FIXTURE_VERSION, samples=comparisons
    )


def render_text(report: runner.ComparisonReport, topologies: Sequence[str]) -> str:
    """把对照报告渲染为可读文本，字段按固定顺序输出以保证确定。"""
    lines = [
        f"fixture 版本：{report.fixture_version}",
        f"拓扑：{', '.join(topologies)}",
        "",
    ]
    for sample in report.samples:
        lines.append(f"[{sample.sample_key}] raw={sample.raw!r}")
        for outcome in sample.outcomes:
            status = "成功" if outcome.ok else "失败"
            error = f" 错误={outcome.error!r}" if outcome.error else ""
            final_state = json.dumps(
                outcome.final_state, ensure_ascii=False, sort_keys=True
            )
            lines.append(
                f"  - {outcome.topology}: {status}"
                f" 执行顺序={list(outcome.executed_order)}"
                f" 最终状态={final_state}{error}"
            )
    return "\n".join(lines)


def render_json(report: runner.ComparisonReport, topologies: Sequence[str]) -> str:
    """把对照报告渲染为固定顺序的 JSON 文本。"""
    payload = report.as_dict()
    payload["topologies"] = list(topologies)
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

    topologies = _topologies(args.topology)
    report = build_report(topologies)
    if args.format == "json":
        output = render_json(report, topologies)
    else:
        output = render_text(report, topologies)
    print(output, file=stdout)
    return EXIT_OK


def main(argv: Optional[Sequence[str]] = None) -> int:
    """控制台入口：解析参数、运行实验并打印结果，返回进程退出码。"""
    return run(argv)


if __name__ == "__main__":
    sys.exit(main())
