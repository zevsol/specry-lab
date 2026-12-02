"""实验共用基线：合成需求、假设动作表与可复用 Mock 状态。

这里出现的动作名称、执行顺序与组合方式全部是**可替换假设**，仅用于让三种
拓扑拥有相同的输入输出以便比较，**不构成** Specry 已确认的产品能力目录或
生产边界。禁止从本模块的命名推导生产边界。

本模块不访问网络、不调用 LLM 或付费 API：所有数据都在内存中确定性构造，
没有 I/O、随机数或时间依赖，因此重复构建得到完全相同的对象。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

# 版本标签：用于把这份基线固定下来，保证不同拓扑与测试消费的是同一版本输入。
FIXTURE_VERSION = "fixture-2026.12.02"


@dataclass(frozen=True)
class MockRequirement:
    """一份合成需求，附带版本标签与验收标准，作为所有拓扑的共同输入。"""

    id: str
    title: str
    description: str
    acceptance_criteria: Tuple[str, ...]
    version: str = FIXTURE_VERSION

    def as_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "acceptance_criteria": list(self.acceptance_criteria),
            "version": self.version,
        }


@dataclass(frozen=True)
class ActionSpec:
    """一条假设动作：名称、类别、输入键、输出键与说明。

    kind 取值为 "state"（状态更新）、"branch"（分支）或 "failure"（失败项），
    仅用于让拓扑样本拥有同等的分支、状态更新与失败输入，不代表真实能力分类。
    """

    name: str
    kind: str
    inputs: Tuple[str, ...]
    outputs: Tuple[str, ...]
    description: str

    def as_dict(self) -> Dict[str, object]:
        return {
            "name": self.name,
            "kind": self.kind,
            "inputs": list(self.inputs),
            "outputs": list(self.outputs),
            "description": self.description,
        }


@dataclass(frozen=True)
class SampleInput:
    """带预期分支类别与失败标记的样本输入，用于覆盖正常与失败路径。"""

    key: str
    raw: str
    expected_kind: str
    should_fail: bool = False

    def as_dict(self) -> Dict[str, object]:
        return {
            "key": self.key,
            "raw": self.raw,
            "expected_kind": self.expected_kind,
            "should_fail": self.should_fail,
        }


class MockState:
    """可复用的内存状态，供三种拓扑写入、读取与重置。

    每次通过 ``fresh_state()`` 获取独立实例，互不影响；内容可快照用于断言。
    """

    def __init__(self) -> None:
        self._data: Dict[str, object] = {}

    def set(self, key: str, value: object) -> "MockState":
        self._data[key] = value
        return self

    def get(self, key: str, default: object = None) -> object:
        return self._data.get(key, default)

    def has(self, key: str) -> bool:
        return key in self._data

    def update(self, mapping: Dict[str, object]) -> "MockState":
        self._data.update(mapping)
        return self

    def snapshot(self) -> Dict[str, object]:
        return dict(self._data)

    def reset(self) -> "MockState":
        self._data.clear()
        return self

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, MockState):
            return NotImplemented
        return self._data == other._data

    def __repr__(self) -> str:
        return f"MockState({self._data!r})"


def build_requirement() -> MockRequirement:
    """返回同一份合成需求（每次内容相同，实例相互独立）。"""
    return MockRequirement(
        id="REQ-001",
        title="代码片段理解与测试建议",
        description=(
            "输入一段代码片段，系统应：1) 解析并规范化片段；"
            "2) 按片段类型分支为函数、类或未知；3) 生成自然语言摘要；"
            "4) 给出可执行的单元测试建议。空输入或无法识别的片段应产出明确失败。"
        ),
        acceptance_criteria=(
            "函数与类片段都能得到测试建议",
            "空输入产生可读的失败结果",
            "未知片段按失败分支处理且不产出建议",
        ),
        version=FIXTURE_VERSION,
    )


def build_action_table() -> Tuple[ActionSpec, ...]:
    """返回假设动作表，顺序固定，供三种拓扑消费相同输入输出。"""
    return (
        ActionSpec(
            name="parse_code",
            kind="state",
            inputs=("raw",),
            outputs=("normalized",),
            description="解析并规范化输入片段",
        ),
        ActionSpec(
            name="classify_fragment",
            kind="branch",
            inputs=("normalized",),
            outputs=("fragment_kind",),
            description="按片段类型分支为函数、类或未知",
        ),
        ActionSpec(
            name="summarize_fragment",
            kind="state",
            inputs=("normalized", "fragment_kind"),
            outputs=("summary",),
            description="生成片段摘要",
        ),
        ActionSpec(
            name="suggest_tests",
            kind="state",
            inputs=("summary", "fragment_kind"),
            outputs=("tests",),
            description="给出单元测试建议",
        ),
        ActionSpec(
            name="validate_input",
            kind="failure",
            inputs=("raw",),
            outputs=("error",),
            description="拒绝空或未知输入并产出失败结果",
        ),
    )


def build_sample_inputs() -> Tuple[SampleInput, ...]:
    """返回覆盖正常分支与失败项的样本输入。"""
    return (
        SampleInput(
            key="function",
            raw="def add(a, b):\n    return a + b\n",
            expected_kind="function",
        ),
        SampleInput(
            key="class",
            raw="class Counter:\n    def __init__(self):\n        self.n = 0\n",
            expected_kind="class",
        ),
        SampleInput(
            key="empty",
            raw="",
            expected_kind="unknown",
            should_fail=True,
        ),
        SampleInput(
            key="unknown",
            raw="print(1)",
            expected_kind="unknown",
            should_fail=True,
        ),
    )


def fresh_state() -> MockState:
    """返回一个空的、与其他实例隔离的可复用 Mock 状态。"""
    return MockState()


def build_fixture_bundle() -> Dict[str, object]:
    """一次性构造需求、动作表、样本输入与全新状态，便于汇总调用。"""
    return {
        "version": FIXTURE_VERSION,
        "requirement": build_requirement(),
        "actions": build_action_table(),
        "samples": build_sample_inputs(),
        "state": fresh_state(),
    }
