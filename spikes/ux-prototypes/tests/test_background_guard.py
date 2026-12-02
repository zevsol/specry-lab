"""验证显式 Mock 风险事件的触发依据、提示时机与用户后续动作。"""

import json
import socket
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import background_guard  # noqa: E402
import scenario  # noqa: E402


def _event(session, kind):
    return next(event for event in session["events"] if event["kind"] == kind)


class BackgroundRiskEventTests(unittest.TestCase):
    def test_explicit_mock_event_contains_shared_trigger_basis_and_evidence(self):
        bundle = scenario.build_scenario_bundle()
        risk = bundle["risk_signal"]

        event = background_guard.build_mock_risk_event(bundle)

        self.assertEqual(event["source"], background_guard.EVENT_SOURCE_EXPLICIT_MOCK)
        self.assertEqual(event["risk_signal_id"], risk.id)
        self.assertEqual(event["requirement_id"], risk.requirement_id)
        self.assertEqual(event["candidate_option_id"], "OPT-A")
        self.assertEqual(event["trigger_basis"], risk.trigger_basis)
        self.assertEqual(
            event["stale_related_node_ids"], ["NODE-CANVAS", "NODE-CLI"]
        )

    def test_explicit_event_flows_into_trigger_check_without_environment_scan(self):
        bundle = scenario.build_scenario_bundle()
        event = background_guard.build_mock_risk_event(bundle)

        session = background_guard.run(bundle, event)
        received = _event(session, background_guard.EVENT_RISK_RECEIVED)
        trigger = _event(session, background_guard.EVENT_TRIGGER_CHECK)

        self.assertEqual(received["mock_event"], event)
        self.assertEqual(trigger["mock_event_id"], event["id"])
        self.assertEqual(trigger["trigger_basis"], event["trigger_basis"])
        self.assertEqual(
            trigger["related_node_ids"],
            list(bundle["risk_signal"].related_node_ids),
        )
        self.assertEqual(session["trigger_basis"], event["trigger_basis"])

    def test_replaceable_trigger_basis_is_not_hard_coded(self):
        bundle = scenario.build_scenario_bundle()
        risk = replace(
            bundle["risk_signal"], trigger_basis="可替换的显式 Mock 触发依据"
        )
        bundle["risk_signal"] = risk
        event = background_guard.build_mock_risk_event(bundle)

        session = background_guard.run(bundle, event)

        self.assertEqual(session["trigger_basis"], "可替换的显式 Mock 触发依据")
        self.assertEqual(
            _event(session, background_guard.EVENT_TRIGGER_CHECK)["text"],
            risk.trigger_basis,
        )


class BackgroundPromptTests(unittest.TestCase):
    def test_default_events_are_ordered_and_mark_user_and_system_actions(self):
        session = background_guard.run()

        self.assertEqual(
            [event["event"] for event in session["events"]], list(range(1, 7))
        )
        self.assertEqual(
            [event["kind"] for event in session["events"]],
            [
                background_guard.EVENT_RISK_RECEIVED,
                background_guard.EVENT_TRIGGER_CHECK,
                background_guard.EVENT_PROMPT,
                background_guard.EVENT_USER_ACTION,
                background_guard.EVENT_FEEDBACK,
                background_guard.EVENT_END,
            ],
        )
        self.assertEqual(
            [event["actor"] for event in session["events"]],
            [
                background_guard.ACTOR_SYSTEM,
                background_guard.ACTOR_SYSTEM,
                background_guard.ACTOR_SYSTEM,
                background_guard.ACTOR_USER,
                background_guard.ACTOR_SYSTEM,
                background_guard.ACTOR_SYSTEM,
            ],
        )

    def test_prompt_waits_until_after_current_edit_and_is_non_blocking(self):
        session = background_guard.run()
        prompt = _event(session, background_guard.EVENT_PROMPT)
        risk = scenario.build_risk_signal()

        self.assertTrue(session["prompted"])
        self.assertEqual(session["prompt_timing"], background_guard.PROMPT_AFTER_CURRENT_EDIT)
        self.assertTrue(prompt["visible"])
        self.assertFalse(prompt["blocking"])
        self.assertEqual(prompt["timing"], background_guard.PROMPT_AFTER_CURRENT_EDIT)
        self.assertEqual(prompt["summary"], risk.summary)
        self.assertEqual(prompt["suggested_actions"], list(risk.suggested_actions))

    def test_silent_branch_keeps_trigger_record_without_showing_prompt(self):
        session = background_guard.run(
            notify=False, user_action=background_guard.ACTION_DEFER
        )
        silent = _event(session, background_guard.EVENT_SILENT)

        self.assertFalse(session["prompted"])
        self.assertEqual(session["prompt_timing"], background_guard.PROMPT_NOT_SHOWN)
        self.assertFalse(silent["visible"])
        self.assertFalse(silent["blocking"])
        self.assertEqual(silent["timing"], background_guard.PROMPT_NOT_SHOWN)
        self.assertEqual(
            _event(session, background_guard.EVENT_TRIGGER_CHECK)["trigger_basis"],
            scenario.build_risk_signal().trigger_basis,
        )
        self.assertFalse(
            any(
                event["kind"] == background_guard.EVENT_PROMPT
                for event in session["events"]
            )
        )


class BackgroundUserActionTests(unittest.TestCase):
    def test_review_action_uses_shared_suggestion_and_opens_review(self):
        session = background_guard.run(user_action=background_guard.ACTION_REVIEW)
        action = _event(session, background_guard.EVENT_USER_ACTION)
        feedback = _event(session, background_guard.EVENT_FEEDBACK)

        self.assertEqual(session["user_action"], background_guard.ACTION_REVIEW)
        self.assertEqual(action["label"], scenario.build_risk_signal().suggested_actions[0])
        self.assertEqual(feedback["feedback_kind"], background_guard.FEEDBACK_REVIEW_OPENED)
        self.assertEqual(session["end_state"], background_guard.END_STATE_REVIEWING)

    def test_defer_action_waits_without_resolving_risk(self):
        session = background_guard.run(user_action=background_guard.ACTION_DEFER)
        action = _event(session, background_guard.EVENT_USER_ACTION)

        self.assertEqual(action["label"], "稍后处理")
        self.assertEqual(session["end_state"], background_guard.END_STATE_WAITING)
        self.assertEqual(session["resolution"], scenario.CONFIRMATION_NEEDS_DECISION)
        self.assertEqual(session["uncertain"], [scenario.build_risk_signal().id])

    def test_ignore_action_is_explicit_and_does_not_confirm_pending_impact(self):
        session = background_guard.run(user_action=background_guard.ACTION_IGNORE)
        feedback = _event(session, background_guard.EVENT_FEEDBACK)

        self.assertEqual(session["user_action"], background_guard.ACTION_IGNORE)
        self.assertEqual(feedback["feedback_kind"], background_guard.FEEDBACK_RISK_IGNORED)
        self.assertEqual(session["end_state"], background_guard.END_STATE_IGNORED)
        self.assertEqual(session["resolution"], scenario.CONFIRMATION_NEEDS_DECISION)
        self.assertEqual(feedback["uncertain"], [scenario.build_risk_signal().id])

    def test_unknown_user_action_is_an_explicit_error(self):
        for operation in (background_guard.build_events, background_guard.run):
            with self.subTest(operation=operation.__name__):
                with self.assertRaisesRegex(ValueError, "未知风险后续动作"):
                    operation(user_action="missing")


class BackgroundSessionTests(unittest.TestCase):
    def test_cross_check_all_true(self):
        checks = background_guard.cross_check()

        self.assertTrue(checks)
        for name, passed in checks.items():
            self.assertTrue(passed, f"cross_check[{name!r}] 未命中")

    def test_sessions_and_serialization_are_deterministic(self):
        cases = (
            {},
            {"notify": False, "user_action": background_guard.ACTION_DEFER},
            {"user_action": background_guard.ACTION_IGNORE},
        )
        for kwargs in cases:
            with self.subTest(kwargs=tuple(kwargs)):
                self.assertEqual(
                    background_guard.run(**kwargs), background_guard.run(**kwargs)
                )
                self.assertEqual(
                    background_guard.serialize(**kwargs),
                    background_guard.serialize(**kwargs),
                )

    def test_serialization_round_trips_complete_session_to_json(self):
        payload = json.loads(background_guard.serialize())

        self.assertEqual(payload["form"], background_guard.FORM_BACKGROUND)
        self.assertEqual(payload["version"], scenario.SCENARIO_VERSION)
        self.assertEqual(payload["risk_signal_id"], scenario.build_risk_signal().id)
        self.assertEqual(len(payload["events"]), 6)
        self.assertEqual(payload["end_state"], background_guard.END_STATE_REVIEWING)

    def test_running_guard_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("显式 Mock 风险事件不应访问网络")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            self.assertEqual(len(background_guard.run()["events"]), 6)
            self.assertIsInstance(background_guard.serialize(), str)
            self.assertTrue(background_guard.cross_check()["trigger_basis_matches"])


if __name__ == "__main__":
    unittest.main()
