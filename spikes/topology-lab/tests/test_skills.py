"""skills.py 的单元测试：验证按需求选择、依赖组合、轨迹与跨拓扑可比性。

Composable Skills 把「选择」显式化为一次决策：成功分支跳过失败校验，失败分支
跳过摘要与建议；选中的动作再按输入/输出依赖组合成执行顺序。本文件覆盖选择、
正常流转、失败注入、确定性，并把最终语义状态与 Pipeline / Blackboard 作对照。

注入的 Mock 动作与真实实现一样是**可替换假设**，仅用于验证 Composable Skills 机制。
"""

import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixtures / skills 模块。
_TOPOLOGY_LAB = Path(__file__).resolve().parents[1]
if str(_TOPOLOGY_LAB) not in sys.path:
    sys.path.insert(0, str(_TOPOLOGY_LAB))

import blackboard  # noqa: E402
import fixtures  # noqa: E402
import pipeline  # noqa: E402
import skills  # noqa: E402


def _raising_fn(message="注入的技能失败"):
    """返回一个在调用时抛异常的 Mock 动作函数。"""

    def _fn(state):
        raise RuntimeError(message)

    return _fn


def _replace_fn(composer, name, fn):
    """复用默认动作的输入/输出键，仅替换作用函数。"""
    existing = {skill.name: skill for skill in composer.skills}[name]
    composer.replace_skill(
        name,
        skills.Skill(
            name=existing.name,
            kind=existing.kind,
            inputs=existing.inputs,
            outputs=existing.outputs,
            fn=fn,
        ),
    )
    return composer


class ComposerCatalogTests(unittest.TestCase):
    """验证默认目录与共享动作表一致，且覆盖状态、分支与失败项。"""

    def test_default_catalog_matches_action_table(self):
        composer = skills.build_default_composer()
        expected = tuple(action.name for action in fixtures.build_action_table())
        self.assertEqual(composer.catalog, expected)

    def test_catalog_covers_state_branch_and_failure(self):
        composer = skills.build_default_composer()
        kinds = {skill.kind for skill in composer.skills}
        self.assertIn("state", kinds)
        self.assertIn("branch", kinds)
        self.assertIn("failure", kinds)

    def test_add_skill_appends_to_catalog(self):
        composer = skills.Composer()
        composer.add_skill(
            skills.Skill(
                name="extra",
                kind="state",
                inputs=("tests",),
                outputs=("extra_out",),
                fn=lambda state: state.set("extra_out", 1),
            )
        )
        self.assertEqual(composer.catalog[-1], "extra")

    def test_replace_unknown_skill_raises(self):
        composer = skills.build_default_composer()
        with self.assertRaises(KeyError):
            composer.replace_skill(
                "no_such_skill",
                skills.Skill("no_such_skill", "state", (), (), lambda s: None),
            )


class SelectionTests(unittest.TestCase):
    """验证按需求选择：成功分支跳过失败校验，失败分支跳过摘要与建议。"""

    def test_function_branch_selects_summary_tests_and_skips_validate(self):
        composer = skills.build_default_composer()
        selection = composer.select("def f():\n    pass\n")
        self.assertEqual(
            selection.selected,
            ("parse_code", "classify_fragment", "summarize_fragment", "suggest_tests"),
        )
        self.assertEqual(selection.skipped, ("validate_input",))

    def test_class_branch_has_same_selection_shape(self):
        composer = skills.build_default_composer()
        selection = composer.select("class A:\n    pass\n")
        self.assertIn("suggest_tests", selection.selected)
        self.assertIn("validate_input", selection.skipped)

    def test_failure_branch_selects_validate_and_skips_summary_tests(self):
        composer = skills.build_default_composer()
        for raw in ("", "print(1)"):
            selection = composer.select(raw)
            self.assertIn("validate_input", selection.selected)
            self.assertNotIn("summarize_fragment", selection.selected)
            self.assertNotIn("suggest_tests", selection.selected)

    def test_selection_partitions_catalog(self):
        composer = skills.build_default_composer()
        selection = composer.select("def f():\n    pass\n")
        self.assertEqual(
            set(selection.selected) | set(selection.skipped), set(composer.catalog)
        )
        self.assertFalse(set(selection.selected) & set(selection.skipped))

    def test_rationale_covers_every_catalog_skill_deterministically(self):
        composer = skills.build_default_composer()
        first = composer.select("def f():\n    pass\n")
        second = composer.select("def f():\n    pass\n")
        self.assertEqual(first.rationale, second.rationale)
        self.assertEqual(tuple(name for name, _ in first.rationale), composer.catalog)

    def test_subset_catalog_selects_only_available_skills(self):
        composer = skills.Composer(
            (
                skills.Skill(
                    "parse_code",
                    "state",
                    ("raw",),
                    ("normalized",),
                    skills._act_parse_code,
                ),
                skills.Skill(
                    "classify_fragment",
                    "branch",
                    ("normalized",),
                    ("fragment_kind",),
                    skills._act_classify_fragment,
                ),
            )
        )
        selection = composer.select("def f():\n    pass\n")
        self.assertEqual(selection.selected, ("parse_code", "classify_fragment"))
        self.assertEqual(selection.skipped, ())


class SkillsRunTests(unittest.TestCase):
    """验证正常流转与失败/边界路径的最终状态。"""

    def _run(self, sample):
        return skills.build_default_composer().run(sample.raw)

    def test_function_happy_path(self):
        sample = fixtures.build_sample_inputs()[0]
        result = self._run(sample)
        self.assertTrue(result.ok)
        self.assertEqual(result.error, "")
        self.assertEqual(result.final_state["fragment_kind"], "function")
        self.assertEqual(result.final_state["tests"], ["test_function_happy_path"])
        self.assertIn("function", result.final_state["summary"])
        self.assertNotIn("error", result.final_state)

    def test_class_happy_path(self):
        sample = fixtures.build_sample_inputs()[1]
        result = self._run(sample)
        self.assertTrue(result.ok)
        self.assertEqual(result.final_state["fragment_kind"], "class")
        self.assertEqual(result.final_state["tests"], ["test_class_happy_path"])
        self.assertNotIn("error", result.final_state)

    def test_empty_input_fails_with_readable_error(self):
        sample = fixtures.build_sample_inputs()[2]
        result = self._run(sample)
        self.assertFalse(result.ok)
        self.assertIn("空输入", result.error)
        self.assertEqual(result.final_state["fragment_kind"], "unknown")
        # 失败分支显式跳过摘要与建议，最终状态不产出这两个键。
        self.assertNotIn("summary", result.final_state)
        self.assertNotIn("tests", result.final_state)

    def test_unknown_input_fails_with_readable_error(self):
        sample = fixtures.build_sample_inputs()[3]
        result = self._run(sample)
        self.assertFalse(result.ok)
        self.assertIn("未知片段", result.error)
        self.assertEqual(result.final_state["fragment_kind"], "unknown")
        self.assertNotIn("summary", result.final_state)
        self.assertNotIn("tests", result.final_state)


class SkillsTrajectoryTests(unittest.TestCase):
    """验证执行轨迹按依赖组合顺序记录，且输入/输出与声明键一致。"""

    def test_success_trajectory_follows_dependency_order(self):
        result = skills.build_default_composer().run("def f():\n    pass\n")
        self.assertEqual(
            tuple(trace.skill for trace in result.trajectory),
            ("parse_code", "classify_fragment", "summarize_fragment", "suggest_tests"),
        )

    def test_failure_trajectory_contains_validate_only_after_branch(self):
        result = skills.build_default_composer().run("print(1)")
        self.assertEqual(
            tuple(trace.skill for trace in result.trajectory),
            ("parse_code", "classify_fragment", "validate_input"),
        )

    def test_outputs_match_declared_keys(self):
        result = skills.build_default_composer().run("def f():\n    pass\n")
        table = {action.name: action for action in fixtures.build_action_table()}
        for trace in result.trajectory:
            spec = table[trace.skill]
            self.assertEqual(set(trace.outputs.keys()), set(spec.outputs))

    def test_inputs_feed_from_prior_outputs(self):
        result = skills.build_default_composer().run("def f():\n    pass\n")
        traces = {trace.skill: trace for trace in result.trajectory}
        self.assertEqual(
            traces["classify_fragment"].inputs["normalized"],
            traces["parse_code"].outputs["normalized"],
        )
        self.assertEqual(
            traces["summarize_fragment"].inputs["fragment_kind"],
            traces["classify_fragment"].outputs["fragment_kind"],
        )
        self.assertEqual(
            traces["suggest_tests"].inputs["summary"],
            traces["summarize_fragment"].outputs["summary"],
        )

    def test_indices_are_contiguous(self):
        result = skills.build_default_composer().run("def f():\n    pass\n")
        self.assertEqual(
            [trace.index for trace in result.trajectory],
            list(range(len(result.trajectory))),
        )


class SkillsFailureInjectionTests(unittest.TestCase):
    """注入失败动作时，失败被记录，依赖其产出的下游被跳过，独立动作继续运行。"""

    def test_raising_skill_is_recorded_not_raised(self):
        composer = _replace_fn(
            skills.build_default_composer(), "summarize_fragment", _raising_fn("boom 失败")
        )
        result = composer.run("def f():\n    pass\n")
        self.assertFalse(result.ok)
        self.assertIn("boom 失败", result.error)
        self.assertEqual(len(result.failures), 1)
        self.assertEqual(result.failures[0].skill, "summarize_fragment")
        self.assertEqual(result.failures[0].error, "boom 失败")

    def test_raising_skill_skips_dependent_downstream(self):
        composer = _replace_fn(
            skills.build_default_composer(), "summarize_fragment", _raising_fn("boom")
        )
        result = composer.run("def f():\n    pass\n")
        # suggest_tests 依赖 summary，summary 未产出 → 被跳过。
        self.assertNotIn("summary", result.final_state)
        self.assertNotIn("tests", result.final_state)
        self.assertIn("error", result.final_state)
        self.assertEqual(
            tuple(trace.skill for trace in result.trajectory),
            ("parse_code", "classify_fragment"),
        )

    def test_independent_skill_continues_after_sibling_failure(self):
        composer = skills.Composer(
            (
                skills.Skill("boom", "state", ("raw",), ("a",), _raising_fn("boom")),
                skills.Skill(
                    "independent",
                    "state",
                    ("raw",),
                    ("d",),
                    lambda state: state.set("d", 1),
                ),
            )
        )
        result = composer.run_selected("x", ("boom", "independent"))
        self.assertFalse(result.ok)
        self.assertEqual(result.final_state["d"], 1)
        self.assertEqual([trace.skill for trace in result.trajectory], ["independent"])
        self.assertEqual([record.skill for record in result.failures], ["boom"])


class CrossTopologyComparisonTests(unittest.TestCase):
    """验证最终语义状态可与 Pipeline / Blackboard 比较。"""

    def _run_all(self, raw):
        skills_result = skills.build_default_composer().run(raw)
        pipe_result = pipeline.build_default_pipeline().run_on_fresh(raw)
        board_result = blackboard.build_default_blackboard().run(raw)
        return skills_result, pipe_result, board_result

    def test_success_final_state_identical_across_topologies(self):
        for sample in fixtures.build_sample_inputs()[:2]:
            skills_result, pipe_result, board_result = self._run_all(sample.raw)
            self.assertEqual(skills_result.final_state, pipe_result.final_state)
            self.assertEqual(skills_result.final_state, board_result.final_state)
            self.assertTrue(skills_result.ok)
            self.assertTrue(pipe_result.ok)
            self.assertTrue(board_result.ok)

    def test_failure_semantics_comparable_across_topologies(self):
        for sample in fixtures.build_sample_inputs()[2:]:
            skills_result, pipe_result, board_result = self._run_all(sample.raw)
            # 共享语义核心逐键对齐。
            for key in ("raw", "normalized", "fragment_kind"):
                self.assertEqual(
                    skills_result.final_state[key], pipe_result.final_state[key]
                )
                self.assertEqual(
                    skills_result.final_state[key], board_result.final_state[key]
                )
            self.assertFalse(skills_result.ok)
            self.assertEqual(skills_result.ok, pipe_result.ok)
            self.assertEqual(skills_result.ok, board_result.ok)
            self.assertIn("error", skills_result.final_state)
            # 语义：失败分支不产出建议；Pipeline/Blackboard 以空列表表示同一语义。
            self.assertNotIn("tests", skills_result.final_state)
            self.assertEqual(pipe_result.final_state["tests"], [])
            self.assertEqual(board_result.final_state["tests"], [])

    def test_error_messages_align_across_topologies(self):
        for raw in ("", "print(1)"):
            skills_result, pipe_result, board_result = self._run_all(raw)
            self.assertEqual(skills_result.error, pipe_result.error)
            self.assertEqual(skills_result.error, board_result.error)


class SkillsDeterminismTests(unittest.TestCase):
    """验证运行结果确定、可序列化且状态相互隔离。"""

    def test_run_is_deterministic(self):
        raw = "class A:\n    pass\n"
        first = skills.build_default_composer().run(raw).as_dict()
        second = skills.build_default_composer().run(raw).as_dict()
        self.assertEqual(first, second)

    def test_serialization_is_json_friendly(self):
        result = skills.build_default_composer().run("def f():\n    pass\n")
        payload = json.dumps(result.as_dict(), sort_keys=True)
        self.assertIn("selected", payload)
        self.assertIn("skipped", payload)
        self.assertIn("trajectory", payload)

    def test_runs_are_isolated(self):
        composer = skills.build_default_composer()
        first = composer.run("def f():\n    pass\n")
        second = composer.run("print(1)")
        self.assertTrue(first.ok)
        self.assertFalse(second.ok)
        self.assertNotIn("error", first.final_state)
        self.assertIn("error", second.final_state)
        self.assertEqual(first.final_state["fragment_kind"], "function")
        self.assertEqual(second.final_state["fragment_kind"], "unknown")


class SkillsNoNetworkTests(unittest.TestCase):
    """验证构建与运行组合器不产生任何网络调用。"""

    def test_running_skills_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：skills 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            result = skills.build_default_composer().run("def f():\n    pass\n")
            self.assertTrue(result.ok)


if __name__ == "__main__":
    unittest.main()
