"""验证统一播放入口的单形态、四形态对照、确定性与命令行行为。"""

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest import mock

_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import background_guard  # noqa: E402
import canvas_flow  # noqa: E402
import cli_flow  # noqa: E402
import dialogue  # noqa: E402
import runner  # noqa: E402
import scenario  # noqa: E402


class RunnerSessionTests(unittest.TestCase):
    def test_default_plays_all_forms_in_fixed_order_with_shared_context(self):
        playback = runner.run()

        self.assertEqual(playback["forms"], list(runner.FORM_ORDER))
        self.assertEqual(list(playback["sessions"]), list(runner.FORM_ORDER))
        self.assertEqual(list(playback["comparison"]), list(runner.FORM_ORDER))
        self.assertEqual(playback["version"], scenario.SCENARIO_VERSION)
        self.assertEqual(playback["requirement_id"], "REQ-UX-001")
        for session in playback["sessions"].values():
            self.assertEqual(session["version"], scenario.SCENARIO_VERSION)
            self.assertEqual(session["requirement_id"], "REQ-UX-001")

    def test_single_form_returns_only_requested_complete_session(self):
        modules = {
            "dialogue": dialogue,
            "cli": cli_flow,
            "canvas": canvas_flow,
            "background": background_guard,
        }
        for form, module in modules.items():
            with self.subTest(form=form):
                playback = runner.run(form)
                self.assertEqual(playback["forms"], [form])
                self.assertEqual(list(playback["sessions"]), [form])
                self.assertEqual(playback["sessions"][form], module.run())
                self.assertEqual(list(playback["comparison"]), [form])

    def test_every_form_receives_the_same_replaceable_bundle_instance(self):
        bundle = scenario.build_scenario_bundle()
        bundle["requirement"] = replace(
            bundle["requirement"], title="可替换的统一情境"
        )
        patches = [
            mock.patch.object(module, "run", wraps=module.run)
            for module in (dialogue, cli_flow, canvas_flow, background_guard)
        ]
        with patches[0] as dialogue_run, patches[1] as cli_run, patches[
            2
        ] as canvas_run, patches[3] as background_run:
            playback = runner.run(bundle=bundle)

        for call in (
            dialogue_run.call_args,
            cli_run.call_args,
            canvas_run.call_args,
            background_run.call_args,
        ):
            self.assertIs(call.args[0], bundle)
        self.assertEqual(
            playback["sessions"]["dialogue"]["turns"][0]["text"],
            "你好，我会逐轮带你确认需求 REQ-UX-001 的解释与影响。",
        )
        self.assertEqual(
            playback["sessions"]["dialogue"]["turns"][1]["title"],
            "可替换的统一情境",
        )
        self.assertEqual(
            playback["sessions"]["canvas"]["nodes"][0]["title"],
            "可替换的统一情境",
        )

    def test_unknown_form_is_an_explicit_error(self):
        for operation in (runner.run, runner.render_text, runner.serialize):
            with self.subTest(operation=operation.__name__):
                with self.assertRaisesRegex(ValueError, "未知 UX 形态"):
                    operation("missing")


class RunnerComparisonTests(unittest.TestCase):
    def setUp(self):
        self.playback = runner.run()
        self.comparison = self.playback["comparison"]

    def test_user_actions_are_normalized_without_losing_source_records(self):
        expected = {
            "dialogue": (["choice", "confirm"], "turns"),
            "cli": (
                ["command", "command", "command", "command", "confirmation"],
                "steps",
            ),
            "canvas": (["select_node", "expand_relationships"], "events"),
            "background": (["user_action"], "events"),
        }
        for form, (kinds, records_key) in expected.items():
            with self.subTest(form=form):
                actions = self.comparison[form]["user_actions"]
                self.assertEqual([action["kind"] for action in actions], kinds)
                source = self.playback["sessions"][form][records_key]
                actor_key = "speaker" if form == "dialogue" else "actor"
                self.assertEqual(
                    actions,
                    [record for record in source if record[actor_key] == "user"],
                )

    def test_system_feedback_covers_every_simulated_system_record(self):
        for form in runner.FORM_ORDER:
            with self.subTest(form=form):
                _, records_key, _, actor_key = runner._FORM_SPECS[form]
                source = self.playback["sessions"][form][records_key]
                self.assertEqual(
                    self.comparison[form]["system_feedback"],
                    [
                        record
                        for record in source
                        if record[actor_key] == "system"
                    ],
                )
                self.assertTrue(self.comparison[form]["system_feedback"])

    def test_resolution_uncertainty_and_end_states_are_directly_comparable(self):
        risk_id = scenario.build_risk_signal().id
        expected = {
            "dialogue": ("confirmed", "confirmed"),
            "cli": ("confirmed", "confirmed"),
            "canvas": ("needs_decision", "expanded"),
            "background": ("needs_decision", "reviewing"),
        }
        for form, (resolution, end_state) in expected.items():
            with self.subTest(form=form):
                comparison = self.comparison[form]
                self.assertEqual(comparison["resolution"], resolution)
                self.assertEqual(comparison["end_state"], end_state)
                self.assertEqual(comparison["uncertain"], [risk_id])


class RunnerRenderingTests(unittest.TestCase):
    def test_all_form_text_preserves_order_and_comparison_dimensions(self):
        text = runner.render_text()

        positions = [text.index(f"({form})") for form in runner.FORM_ORDER]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("共同情境：REQ-UX-001", text)
        self.assertIn("[用户动作 5 choice]", text)
        self.assertIn("$ specry summary REQ-UX-001", text)
        self.assertIn("[系统反馈 5 feedback]", text)
        self.assertIn("===== 同情境对照摘要 =====", text)
        for form in runner.FORM_ORDER:
            summary = next(
                line for line in text.splitlines() if line.startswith(f"{form} |")
            )
            for dimension in (
                "用户动作=",
                "系统反馈=",
                "确认结果=",
                "不确定状态=RISK-UX-001",
                "结束状态=",
            ):
                self.assertIn(dimension, summary)

    def test_single_form_text_excludes_other_form_playback(self):
        text = runner.render_text("canvas")

        self.assertIn("全局节点画布 (canvas)", text)
        self.assertIn("[用户动作 2 select_node]", text)
        self.assertIn("结束状态=expanded", text)
        for form in ("dialogue", "cli", "background"):
            self.assertNotIn(f"({form})", text)
            self.assertFalse(
                any(line.startswith(f"{form} |") for line in text.splitlines())
            )

    def test_main_supports_default_and_single_form_entry_points(self):
        for argv, expected_forms in (
            ([], runner.FORM_ORDER),
            (["cli"], ("cli",)),
        ):
            with self.subTest(argv=argv):
                stdout = io.StringIO()
                with redirect_stdout(stdout):
                    result = runner.main(argv)
                self.assertEqual(result, 0)
                output = stdout.getvalue()
                self.assertTrue(output.endswith("\n"))
                for form in runner.FORM_ORDER:
                    self.assertEqual(
                        any(
                            line.startswith(f"{form} |")
                            for line in output.splitlines()
                        ),
                        form in expected_forms,
                    )


class RunnerDeterminismTests(unittest.TestCase):
    def test_sessions_text_and_serialization_are_deterministic(self):
        for form in (None, *runner.FORM_ORDER):
            with self.subTest(form=form):
                self.assertEqual(runner.run(form), runner.run(form))
                self.assertEqual(runner.render_text(form), runner.render_text(form))
                self.assertEqual(runner.serialize(form), runner.serialize(form))

    def test_serialization_round_trips_complete_comparison(self):
        payload = json.loads(runner.serialize())

        self.assertEqual(payload["forms"], list(runner.FORM_ORDER))
        self.assertEqual(
            payload["comparison"]["background"]["end_state"], "reviewing"
        )
        self.assertEqual(
            payload["sessions"]["dialogue"]["turns"],
            dialogue.run()["turns"],
        )


if __name__ == "__main__":
    unittest.main()
