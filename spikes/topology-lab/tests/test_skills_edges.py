"""skills.py 的边界测试：动作缺失、组合顺序不兼容、可替换动作及其配置/选择成本。

Composable Skills 把「选择」与「组合」显式化为两步，因此它的边界失败比 Pipeline /
Blackboard 更早出现：引用不在目录中的动作属于**配置缺失**（``UnknownSkillError``），
依赖无法满足（含环）属于**顺序不兼容**（``ValueError``）。本文件把这两类失败与
「按名替换动作实现」的可替换性分开验证，并用 ``CompositionCost`` 量化每次组合的
配置/选择成本，使无法产生结果的场景（缺失/不兼容）也能被对照。

注入的 Mock 动作与真实实现一样是**可替换假设**，仅用于验证 Composable Skills 机制。
"""

import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixtures / skills 模块。
_TOPOLOGY_LAB = Path(__file__).resolve().parents[1]
if str(_TOPOLOGY_LAB) not in sys.path:
    sys.path.insert(0, str(_TOPOLOGY_LAB))

import fixtures  # noqa: E402
import skills  # noqa: E402


def _swap_fn(composer, name, fn):
    """复用现有动作的输入/输出键，仅替换作用函数，模拟「可替换动作」的最小替换。"""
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


class MissingActionTests(unittest.TestCase):
    """引用不在目录中的动作：组合阶段抛显式的配置缺失错误，选择阶段静默求交跳过。"""

    def test_order_unknown_action_raises_unknown_skill_error(self):
        composer = skills.build_default_composer()
        with self.assertRaises(skills.UnknownSkillError) as ctx:
            composer.order(("parse_code", "ghost"))
        self.assertIn("ghost", str(ctx.exception))
        self.assertIn("未在目录中", str(ctx.exception))

    def test_unknown_skill_error_is_a_key_error(self):
        composer = skills.build_default_composer()
        with self.assertRaises(KeyError):
            composer.order(("ghost",))

    def test_run_selected_unknown_action_raises(self):
        composer = skills.build_default_composer()
        with self.assertRaises(skills.UnknownSkillError):
            composer.run_selected("x", ("parse_code", "ghost"))

    def test_select_silently_skips_missing_ideal_actions(self):
        # 目录只有 parse_code：需求理想集里的其余动作缺失，被求交静默跳过而非报错。
        composer = skills.Composer(
            (
                skills.Skill(
                    "parse_code", "state", ("raw",), ("normalized",), skills._act_parse_code
                ),
            )
        )
        selection = composer.select("def f():\n    pass\n")
        self.assertEqual(selection.selected, ("parse_code",))
        self.assertEqual(selection.skipped, ())

    def test_missing_action_cost_is_measurable(self):
        composer = skills.build_default_composer()
        cost = composer.composition_cost(("parse_code", "ghost"))
        self.assertEqual(cost.catalog_size, 5)
        self.assertEqual(cost.selected_count, 2)  # 按请求计数，含缺失动作
        self.assertEqual(cost.skipped_count, 4)
        self.assertEqual(cost.dependency_edges, 1)  # 缺失动作的依赖无法声明，不计入


class IncompatibleOrderTests(unittest.TestCase):
    """依赖无法满足（含环）时组合失败，且失败前后仍可量化成本。"""

    def test_order_unsatisfiable_dependency_raises_value_error(self):
        composer = skills.build_default_composer()
        with self.assertRaises(ValueError) as ctx:
            composer.order(("suggest_tests",))
        self.assertIn("无法满足依赖", str(ctx.exception))
        self.assertIn("suggest_tests", str(ctx.exception))

    def test_order_cycle_raises_value_error(self):
        composer = skills.Composer(
            (
                skills.Skill("a", "state", ("b",), ("a",), lambda s: None),
                skills.Skill("b", "state", ("a",), ("b",), lambda s: None),
            )
        )
        with self.assertRaises(ValueError):
            composer.order(("a", "b"))

    def test_run_selected_incompatible_set_propagates(self):
        composer = skills.build_default_composer()
        with self.assertRaises(ValueError):
            composer.run_selected("x", ("suggest_tests",))

    def test_incompatible_cost_is_still_measurable(self):
        composer = skills.build_default_composer()
        cost = composer.composition_cost(("suggest_tests",))
        self.assertEqual(cost.selected_count, 1)
        self.assertEqual(cost.skipped_count, 4)
        self.assertEqual(cost.dependency_edges, 2)  # summary + fragment_kind


class ReplaceableActionTests(unittest.TestCase):
    """按名替换动作实现：结构（目录/顺序/成本）不变，只有被替换动作的行为改变。"""

    def test_replace_swaps_behavior_keeps_structure(self):
        composer = skills.build_default_composer()
        before = composer.run("def f():\n    pass\n")
        _swap_fn(composer, "summarize_fragment", lambda s: s.set("summary", "REPLACED"))
        after = composer.run("def f():\n    pass\n")

        self.assertEqual(after.final_state["summary"], "REPLACED")
        self.assertEqual(after.final_state["tests"], before.final_state["tests"])
        self.assertEqual(after.final_state["fragment_kind"], before.final_state["fragment_kind"])
        self.assertEqual(
            tuple(t.skill for t in after.trajectory),
            tuple(t.skill for t in before.trajectory),
        )
        self.assertEqual(after.cost, before.cost)  # 替换实现不改变配置/选择成本

    def test_replace_preserves_catalog_position(self):
        composer = skills.build_default_composer()
        _swap_fn(composer, "summarize_fragment", lambda s: s.set("summary", "REPLACED"))
        self.assertEqual(
            composer.catalog,
            ("parse_code", "classify_fragment", "summarize_fragment", "suggest_tests", "validate_input"),
        )

    def test_replace_unknown_action_raises_key_error(self):
        composer = skills.build_default_composer()
        with self.assertRaises(KeyError):
            composer.replace_skill(
                "ghost", skills.Skill("ghost", "state", (), (), lambda s: None)
            )

    def test_replace_with_incompatible_io_breaks_order(self):
        # 可替换动作若改坏输入/输出契约，会让原本可排序的组合变成顺序不兼容。
        composer = skills.build_default_composer()
        composer.replace_skill(
            "suggest_tests",
            skills.Skill(
                "suggest_tests",
                "state",
                ("missing_key",),
                ("tests",),
                lambda s: s.set("tests", []),
            ),
        )
        with self.assertRaises(ValueError):
            composer.run("def f():\n    pass\n")


class CompositionCostTests(unittest.TestCase):
    """量化配置/选择成本：目录规模与依赖边 = 配置成本，选中/跳过数 = 选择成本。"""

    def test_success_branch_cost(self):
        result = skills.build_default_composer().run("def f():\n    pass\n")
        self.assertEqual(result.cost, skills.CompositionCost(5, 4, 1, 6))

    def test_failure_branch_cost(self):
        result = skills.build_default_composer().run("print(1)")
        self.assertEqual(result.cost, skills.CompositionCost(5, 3, 2, 4))

    def test_reduced_catalog_lowers_config_cost(self):
        composer = skills.Composer(
            (
                skills.Skill(
                    "parse_code", "state", ("raw",), ("normalized",), skills._act_parse_code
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
        result = composer.run("def f():\n    pass\n")
        self.assertEqual(result.cost.catalog_size, 2)
        self.assertEqual(result.cost.dependency_edges, 2)
        self.assertEqual(result.cost.selected_count, 2)
        self.assertEqual(result.cost.skipped_count, 0)

    def test_cost_serializes_in_result(self):
        result = skills.build_default_composer().run("def f():\n    pass\n")
        self.assertEqual(result.as_dict()["cost"], result.cost.as_dict())

    def test_cost_matches_standalone_measure(self):
        composer = skills.build_default_composer()
        result = composer.run("def f():\n    pass\n")
        self.assertEqual(composer.composition_cost(result.selected), result.cost)

    def test_cost_is_deterministic(self):
        composer = skills.build_default_composer()
        first = composer.run("def f():\n    pass\n").cost
        second = composer.run("def f():\n    pass\n").cost
        self.assertEqual(first, second)


class EdgeNoNetworkTests(unittest.TestCase):
    """边界路径同样不产生网络调用。"""

    def test_edges_do_not_touch_network(self):
        def _no_socket(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：skills 边界路径不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_no_socket):
            composer = skills.build_default_composer()
            with self.assertRaises(skills.UnknownSkillError):
                composer.order(("ghost",))
            with self.assertRaises(ValueError):
                composer.order(("suggest_tests",))
            _swap_fn(composer, "summarize_fragment", lambda s: s.set("summary", "REPLACED"))
            self.assertEqual(
                composer.run("def f():\n    pass\n").final_state["summary"], "REPLACED"
            )


if __name__ == "__main__":
    unittest.main()
