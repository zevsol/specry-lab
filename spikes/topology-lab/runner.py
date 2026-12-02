"""拓扑对照 runner：用同一 fixture 运行三种拓扑并汇总最终状态、轨迹与失败结果。

三种拓扑（Pipeline、Blackboard、Composable Skills）消费同一份合成需求与假设动作表，
但各自保留机制差异：Pipeline 按固定连接顺序执行，Blackboard 由事件订阅触发，Skills
按需求显式选择并组合。本模块把三种结果统一成可横向对照的归一化字段（最终状态、
执行顺序、失败原因），并给出每一样本的一致性与差异标记，供研究报告逐项观察。

这里出现的动作名称、顺序与组合方式均为**可替换假设**，仅用于让三种拓扑拥有相同
输入输出以便比较，不构成 Specry 已确认的产品能力目录或生产边界。本模块不访问网络、
不调用 LLM 或付费 API，所有可观测内容使用内存对象与固定顺序序列化，不依赖服务或
文件持久化。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import blackboard as blackboard_mod
import fixtures
import pipeline as pipeline_mod
import skills as skills_mod

# 三种拓扑的固定对照顺序，保证汇总输出确定。
TOPOLOGY_NAMES = ("pipeline", "blackboard", "skills")


@dataclass(frozen=True)
class TopologyOutcome:
    """单一拓扑在单一样本上的运行结果，统一成可横向对照的归一化字段。

    ``executed_order`` 是跨拓扑可比的动作执行顺序；``detail`` 保留该拓扑特有的
    观测（连接顺序、事件日志、选择结果、失败片段、组合成本与原始轨迹）。
    """

    topology: str
    sample_key: str
    ok: bool
    error: str
    final_state: Dict[str, object]
    executed_order: Tuple[str, ...]
    detail: Dict[str, object]

    def as_dict(self) -> Dict[str, object]:
        return {
            "topology": self.topology,
            "sample_key": self.sample_key,
            "ok": self.ok,
            "error": self.error,
            "final_state": dict(self.final_state),
            "executed_order": list(self.executed_order),
            "detail": dict(self.detail),
        }


@dataclass(frozen=True)
class SampleComparison:
    """同一份样本在三种拓扑上的对照结果：最终状态、轨迹差异与失败一致性。"""

    sample_key: str
    raw: str
    expected_kind: str
    should_fail: bool
    outcomes: Tuple[TopologyOutcome, ...]

    def outcome(self, topology: str) -> TopologyOutcome:
        for outcome in self.outcomes:
            if outcome.topology == topology:
                return outcome
        raise KeyError(f"未知拓扑：{topology}")

    @property
    def ok_agreement(self) -> bool:
        """三种拓扑是否就成功/失败达成一致。"""
        return len({outcome.ok for outcome in self.outcomes}) == 1

    @property
    def final_state_agreement(self) -> bool:
        """三种拓扑的最终状态是否完全一致。"""
        first = self.outcomes[0].final_state
        return all(outcome.final_state == first for outcome in self.outcomes[1:])

    @property
    def executed_order_agreement(self) -> bool:
        """三种拓扑的执行顺序是否一致。"""
        first = self.outcomes[0].executed_order
        return all(outcome.executed_order == first for outcome in self.outcomes[1:])

    def final_states(self) -> Dict[str, Dict[str, object]]:
        return {outcome.topology: outcome.final_state for outcome in self.outcomes}

    def executed_orders(self) -> Dict[str, Tuple[str, ...]]:
        return {outcome.topology: outcome.executed_order for outcome in self.outcomes}

    def errors(self) -> Dict[str, str]:
        return {outcome.topology: outcome.error for outcome in self.outcomes}

    def as_dict(self) -> Dict[str, object]:
        return {
            "sample_key": self.sample_key,
            "raw": self.raw,
            "expected_kind": self.expected_kind,
            "should_fail": self.should_fail,
            "ok_agreement": self.ok_agreement,
            "final_state_agreement": self.final_state_agreement,
            "executed_order_agreement": self.executed_order_agreement,
            "final_states": self.final_states(),
            "executed_orders": self.executed_orders(),
            "errors": self.errors(),
            "outcomes": [outcome.as_dict() for outcome in self.outcomes],
        }


@dataclass(frozen=True)
class ComparisonReport:
    """一份完整对照报告：fixture 版本标签与逐样本对照结果。"""

    fixture_version: str
    samples: Tuple[SampleComparison, ...]

    def as_dict(self) -> Dict[str, object]:
        return {
            "fixture_version": self.fixture_version,
            "samples": [sample.as_dict() for sample in self.samples],
        }


class Runner:
    """持有三种拓扑的默认实例，用同一 fixture 逐样本运行并汇总对照结果。"""

    def __init__(
        self,
        pipeline: Optional[pipeline_mod.Pipeline] = None,
        blackboard: Optional[blackboard_mod.Blackboard] = None,
        composer: Optional[skills_mod.Composer] = None,
    ) -> None:
        self.pipeline = pipeline if pipeline is not None else pipeline_mod.build_default_pipeline()
        self.blackboard = (
            blackboard if blackboard is not None else blackboard_mod.build_default_blackboard()
        )
        self.composer = composer if composer is not None else skills_mod.build_default_composer()

    def run_outcome(self, topology: str, sample: fixtures.SampleInput) -> TopologyOutcome:
        """在单一样本上运行一种拓扑，产出归一化的对照结果。"""
        raw = sample.raw
        if topology == "pipeline":
            return self._pipeline_outcome(sample, self.pipeline.run_on_fresh(raw))
        if topology == "blackboard":
            return self._blackboard_outcome(sample, self.blackboard.run(raw))
        if topology == "skills":
            return self._skills_outcome(sample, self.composer.run(raw))
        raise ValueError(f"未知拓扑：{topology}")

    def compare(self, samples: Optional[Tuple[fixtures.SampleInput, ...]] = None) -> ComparisonReport:
        """用共享 fixture 的样本集运行三种拓扑，返回完整对照报告。"""
        if samples is None:
            samples = fixtures.build_sample_inputs()
        comparisons = tuple(
            SampleComparison(
                sample_key=sample.key,
                raw=sample.raw,
                expected_kind=sample.expected_kind,
                should_fail=sample.should_fail,
                outcomes=tuple(self.run_outcome(name, sample) for name in TOPOLOGY_NAMES),
            )
            for sample in samples
        )
        return ComparisonReport(fixture_version=fixtures.FIXTURE_VERSION, samples=comparisons)

    @staticmethod
    def _pipeline_outcome(
        sample: fixtures.SampleInput, result: pipeline_mod.PipelineResult
    ) -> TopologyOutcome:
        return TopologyOutcome(
            topology="pipeline",
            sample_key=sample.key,
            ok=result.ok,
            error=result.error,
            final_state=dict(result.final_state),
            executed_order=tuple(trace.name for trace in result.trajectory),
            detail={
                "connection_order": list(result.connection_order),
                "trajectory": [trace.as_dict() for trace in result.trajectory],
            },
        )

    @staticmethod
    def _blackboard_outcome(
        sample: fixtures.SampleInput, result: blackboard_mod.BlackboardResult
    ) -> TopologyOutcome:
        return TopologyOutcome(
            topology="blackboard",
            sample_key=sample.key,
            ok=result.ok,
            error=result.error,
            final_state=dict(result.final_state),
            executed_order=tuple(record.subscriber for record in result.trajectory),
            detail={
                "event_log": list(result.event_log),
                "failures": [record.as_dict() for record in result.failures],
                "trajectory": [record.as_dict() for record in result.trajectory],
            },
        )

    @staticmethod
    def _skills_outcome(
        sample: fixtures.SampleInput, result: skills_mod.SkillsResult
    ) -> TopologyOutcome:
        return TopologyOutcome(
            topology="skills",
            sample_key=sample.key,
            ok=result.ok,
            error=result.error,
            final_state=dict(result.final_state),
            executed_order=tuple(trace.skill for trace in result.trajectory),
            detail={
                "selected": list(result.selected),
                "skipped": list(result.skipped),
                "rationale": [list(pair) for pair in result.rationale],
                "failures": [record.as_dict() for record in result.failures],
                "cost": result.cost.as_dict(),
                "trajectory": [trace.as_dict() for trace in result.trajectory],
            },
        )


def run_comparison(
    samples: Optional[Tuple[fixtures.SampleInput, ...]] = None,
) -> ComparisonReport:
    """使用默认拓扑与共享 fixture 运行三种拓扑，返回对照报告（纯内存、可序列化）。"""
    return Runner().compare(samples)
