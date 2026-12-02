"""Composable Skills 拓扑：按需求选择并组合假设动作的最小实现。

与 Pipeline 的固定连接顺序、Blackboard 的事件订阅不同，Composable Skills 把
「选择」显式化为一次决策：根据需求（合成验收标准）与输入分支挑选假设动作，
再按输入/输出依赖把选中的动作组合成执行顺序。选择结果（选中 / 跳过 / 理由）、
执行轨迹与最终状态一并记录，供与前两种拓扑对照。

这里出现的动作名称、选择规则与组合方式均为**可替换假设**，仅用于让三种拓扑拥有
相同输入输出以便比较，不构成 Specry 已确认的产品能力目录或生产边界。
本模块不访问网络、不调用 LLM 或付费 API，所有结果由内存对象确定生成。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Tuple

from fixtures import MockState, build_action_table, fresh_state


@dataclass(frozen=True)
class Skill:
    """一个可被按需选择的假设动作：名称、类别、输入/输出键与作用于状态的函数。"""

    name: str
    kind: str
    inputs: Tuple[str, ...]
    outputs: Tuple[str, ...]
    fn: Callable[[MockState], None] = field(compare=False, repr=False)


@dataclass(frozen=True)
class Selection:
    """一次按需求选择的结果：选中动作、跳过动作与逐条理由（均保持确定顺序）。"""

    selected: Tuple[str, ...]
    skipped: Tuple[str, ...]
    rationale: Tuple[Tuple[str, str], ...]

    def as_dict(self) -> Dict[str, object]:
        return {
            "selected": list(self.selected),
            "skipped": list(self.skipped),
            "rationale": [list(pair) for pair in self.rationale],
        }


@dataclass(frozen=True)
class SkillTrace:
    """单个动作执行后的轨迹片段，记录该动作消费与产出的键值。"""

    index: int
    skill: str
    inputs: Dict[str, object]
    outputs: Dict[str, object]

    def as_dict(self) -> Dict[str, object]:
        return {
            "index": self.index,
            "skill": self.skill,
            "inputs": dict(self.inputs),
            "outputs": dict(self.outputs),
        }


@dataclass(frozen=True)
class FailureRecord:
    """动作执行抛异常时记录的失败片段，供与 Pipeline / Blackboard 的失败表现对照。"""

    index: int
    skill: str
    error: str

    def as_dict(self) -> Dict[str, object]:
        return {
            "index": self.index,
            "skill": self.skill,
            "error": self.error,
        }


@dataclass(frozen=True)
class CompositionCost:
    """一次组合的配置/选择成本，供对照动作缺失、顺序不兼容与可替换动作的代价。

    ``catalog_size`` 与 ``dependency_edges`` 衡量配置成本（需要声明多少动作与
    依赖边）；``selected_count`` 与 ``skipped_count`` 衡量选择成本（决策需要
    显式排除多少可用动作）。数字只用于 toy 级对照，不推断生产复杂度。
    """

    catalog_size: int
    selected_count: int
    skipped_count: int
    dependency_edges: int

    def as_dict(self) -> Dict[str, object]:
        return {
            "catalog_size": self.catalog_size,
            "selected_count": self.selected_count,
            "skipped_count": self.skipped_count,
            "dependency_edges": self.dependency_edges,
        }


@dataclass(frozen=True)
class SkillsResult:
    """一次运行的最终结果：成功与否、错误信息、最终状态、选择、轨迹、失败片段与成本。"""

    ok: bool
    error: str
    final_state: Dict[str, object]
    selected: Tuple[str, ...]
    skipped: Tuple[str, ...]
    rationale: Tuple[Tuple[str, str], ...]
    trajectory: Tuple[SkillTrace, ...]
    failures: Tuple[FailureRecord, ...]
    cost: CompositionCost

    def as_dict(self) -> Dict[str, object]:
        return {
            "ok": self.ok,
            "error": self.error,
            "final_state": dict(self.final_state),
            "selected": list(self.selected),
            "skipped": list(self.skipped),
            "rationale": [list(pair) for pair in self.rationale],
            "trajectory": [trace.as_dict() for trace in self.trajectory],
            "failures": [record.as_dict() for record in self.failures],
            "cost": self.cost.as_dict(),
        }


class UnknownSkillError(KeyError):
    """组合引用了不在目录中的动作，属于配置缺失，与「依赖无法满足」相区分。"""


class Composer:
    """按需求选择并组合假设动作的组合器。

    组合分两步：``select`` 依据需求与输入分支显式挑选动作并给出理由；``order``
    依据输入/输出依赖把选中的动作排成可执行顺序。``run`` 串联两步并在全新状态上
    执行，``run_selected`` 允许调用方显式指定动作集，绕过需求推导。
    """

    def __init__(self, skills: Tuple[Skill, ...] = ()) -> None:
        self._skills: List[Skill] = list(skills)

    def add_skill(self, skill: Skill) -> "Composer":
        self._skills.append(skill)
        return self

    def replace_skill(self, name: str, skill: Skill) -> "Composer":
        """按名称替换一个动作，保留其余动作及其顺序不变。"""
        for index, existing in enumerate(self._skills):
            if existing.name == name:
                self._skills[index] = skill
                return self
        raise KeyError(f"技能不存在：{name}")

    @property
    def catalog(self) -> Tuple[str, ...]:
        return tuple(skill.name for skill in self._skills)

    @property
    def skills(self) -> Tuple[Skill, ...]:
        return tuple(self._skills)

    def composition_cost(self, selected: Tuple[str, ...]) -> CompositionCost:
        """按给定选中动作集计算配置/选择成本（不执行、不排序）。

        与 ``order`` / ``run`` 解耦，使动作缺失或顺序不兼容等无法产生结果的场景
        也能被量化：``selected_count`` 按调用方请求计数，``dependency_edges`` 只
        累计真实存在动作的输入键数，缺失动作的依赖无法声明故不计入。
        """
        by_name = {skill.name: skill for skill in self._skills}
        dependency_edges = 0
        for name in selected:
            skill = by_name.get(name)
            if skill is not None:
                dependency_edges += len(skill.inputs)
        selected_in_catalog = [name for name in selected if name in by_name]
        return CompositionCost(
            catalog_size=len(self._skills),
            selected_count=len(selected),
            skipped_count=len(by_name) - len(set(selected_in_catalog)),
            dependency_edges=dependency_edges,
        )

    def select(self, raw: str) -> Selection:
        """按需求与输入分支选择动作：成功分支跳过失败校验，失败分支跳过摘要与建议。

        需求（``build_requirement`` 的验收标准）可归纳为：函数/类分支需要摘要与测试
        建议；空输入与未知片段分支需要可读失败结果、且不产出建议。选择逻辑把这两类
        需要映射到动作集合，并与可用目录求交，保证选择只发生在真实存在的能力上。
        """
        kind = _classify(_normalize(raw))
        empty = not _normalize(raw)
        if kind in ("function", "class"):
            ideal = ("parse_code", "classify_fragment", "summarize_fragment", "suggest_tests")
        else:
            ideal = ("parse_code", "classify_fragment", "validate_input")
        catalog = self.catalog
        selected = tuple(name for name in ideal if name in catalog)
        selected_set = set(selected)
        skipped = tuple(name for name in catalog if name not in selected_set)
        reasons = _reasons_for(kind, empty)
        rationale = tuple((name, reasons.get(name, "未声明理由")) for name in catalog)
        return Selection(selected=selected, skipped=skipped, rationale=rationale)

    def order(self, selected: Tuple[str, ...]) -> Tuple[str, ...]:
        """依据输入/输出依赖把选中动作排成确定的可执行顺序。

        ``raw`` 是唯一的初始就绪键；反复挑选「输入已全部就绪」的动作并把它产出的键
        标记为就绪，直到选中集合耗尽。该顺序由依赖关系推导，而非硬编码的连接顺序。
        """
        by_name = {skill.name: skill for skill in self._skills}
        missing = [name for name in selected if name not in by_name]
        if missing:
            raise UnknownSkillError("未在目录中的动作：" + ", ".join(missing))
        available = {"raw"}
        remaining = list(selected)
        ordered: List[str] = []
        while remaining:
            for index, name in enumerate(remaining):
                skill = by_name[name]
                if all(key in available for key in skill.inputs):
                    ordered.append(name)
                    available.update(skill.outputs)
                    remaining.pop(index)
                    break
            else:
                raise ValueError("无法满足依赖，无法排序：" + ", ".join(remaining))
        return tuple(ordered)

    def run(self, raw: str) -> SkillsResult:
        """按需求选择后组合执行，返回最终状态、选择、轨迹与失败结果。"""
        return self._execute(raw, self.select(raw))

    def run_selected(self, raw: str, selected: Tuple[str, ...]) -> SkillsResult:
        """显式指定动作集后组合执行，跳过需求推导，供自定义组合与失败注入使用。"""
        catalog = self.catalog
        skipped = tuple(name for name in catalog if name not in selected)
        rationale = tuple(
            (name, "显式指定" if name in selected else "未指定") for name in catalog
        )
        selection = Selection(selected=tuple(selected), skipped=skipped, rationale=rationale)
        return self._execute(raw, selection)

    def _execute(self, raw: str, selection: Selection) -> SkillsResult:
        cost = self.composition_cost(selection.selected)
        state = fresh_state()
        state.set("raw", raw)
        by_name = {skill.name: skill for skill in self._skills}
        trajectory: List[SkillTrace] = []
        failures: List[FailureRecord] = []
        for name in self.order(selection.selected):
            skill = by_name[name]
            # 上游失败导致依赖键缺失时跳过，与 Blackboard 的「缺失输入不触发」语义对齐。
            if not all(state.has(key) for key in skill.inputs):
                continue
            inputs = {key: state.get(key) for key in skill.inputs}
            try:
                skill.fn(state)
            except Exception as exc:  # 实验刻意捕获注入动作的失败
                failures.append(
                    FailureRecord(index=len(failures), skill=name, error=str(exc))
                )
                state.set("error", f"技能 {name} 执行失败：{exc}")
                continue
            outputs = {key: state.get(key) for key in skill.outputs}
            trajectory.append(
                SkillTrace(index=len(trajectory), skill=name, inputs=inputs, outputs=outputs)
            )
        error = state.get("error")
        return SkillsResult(
            ok=error is None,
            error="" if error is None else str(error),
            final_state=state.snapshot(),
            selected=selection.selected,
            skipped=selection.skipped,
            rationale=selection.rationale,
            trajectory=tuple(trajectory),
            failures=tuple(failures),
            cost=cost,
        )


# ---- 分支判定与选择理由（可替换假设） ----


def _normalize(raw: str) -> str:
    return raw.strip()


def _classify(normalized: str) -> str:
    if normalized.startswith("def "):
        return "function"
    if normalized.startswith("class "):
        return "class"
    return "unknown"


def _reasons_for(kind: str, empty: bool) -> Dict[str, str]:
    """按分支给出每个假设动作的选择/跳过理由，供轨迹与报告观察选择成本。"""
    reasons = {
        "parse_code": "始终解析并规范化输入",
        "classify_fragment": "始终按片段类型分支",
    }
    if kind in ("function", "class"):
        reasons["summarize_fragment"] = f"{kind} 分支需要生成摘要"
        reasons["suggest_tests"] = f"{kind} 分支需要测试建议"
        reasons["validate_input"] = "成功分支无需失败校验"
    elif empty:
        reasons["validate_input"] = "空输入需要可读失败结果"
        reasons["summarize_fragment"] = "失败分支不生成摘要"
        reasons["suggest_tests"] = "未知片段不产出建议"
    else:
        reasons["validate_input"] = "未知片段需要可读失败结果"
        reasons["summarize_fragment"] = "失败分支不生成摘要"
        reasons["suggest_tests"] = "未知片段不产出建议"
    return reasons


# ---- 假设动作实现（可替换） ----

def _act_parse_code(state: MockState) -> None:
    state.set("normalized", str(state.get("raw", "")).strip())


def _act_classify_fragment(state: MockState) -> None:
    normalized = str(state.get("normalized", ""))
    state.set("fragment_kind", _classify(normalized))


def _act_summarize_fragment(state: MockState) -> None:
    kind = str(state.get("fragment_kind", "unknown"))
    normalized = str(state.get("normalized", ""))
    state.set("summary", f"{kind} 片段，共 {len(normalized)} 字符")


def _act_suggest_tests(state: MockState) -> None:
    kind = str(state.get("fragment_kind", "unknown"))
    state.set("tests", [] if kind == "unknown" else [f"test_{kind}_happy_path"])


def _act_validate_input(state: MockState) -> None:
    raw = str(state.get("raw", ""))
    kind = str(state.get("fragment_kind", "unknown"))
    if not raw.strip():
        state.set("error", "空输入：无法解析")
    elif kind == "unknown":
        state.set("error", "未知片段：无法生成建议")


_ACTION_FUNCTIONS: Dict[str, Callable[[MockState], None]] = {
    "parse_code": _act_parse_code,
    "classify_fragment": _act_classify_fragment,
    "summarize_fragment": _act_summarize_fragment,
    "suggest_tests": _act_suggest_tests,
    "validate_input": _act_validate_input,
}

# validate_input 除了动作表声明的 raw 之外，还依赖 classify_fragment 产出的
# fragment_kind 才能判定失败分支；Composable Skills 把这一依赖显式化为输入键。
_EXTRA_INPUTS: Dict[str, Tuple[str, ...]] = {
    "validate_input": ("fragment_kind",),
}


def build_default_composer() -> Composer:
    """按共享动作表构造默认组合器，动作的输入/输出键与实现为可替换假设。"""
    skills = tuple(
        Skill(
            name=spec.name,
            kind=spec.kind,
            inputs=tuple(spec.inputs) + _EXTRA_INPUTS.get(spec.name, ()),
            outputs=spec.outputs,
            fn=_ACTION_FUNCTIONS[spec.name],
        )
        for spec in build_action_table()
    )
    return Composer(skills)
