"""后台护栏边界测试：无风险、重复告警、未登记风险与提醒代价对照。"""

import copy
import sys
import unittest
from pathlib import Path

_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import background_guard  # noqa: E402


def _duplicate_registered_events():
    first = background_guard.build_mock_risk_event()
    second = dict(first, id="MOCK-RISK-EVENT-002")
    return [first, second]


class BackgroundNoRiskTests(unittest.TestCase):
    def test_no_risk_has_no_interruption_or_missed_report_in_either_mode(self):
        comparison = background_guard.compare_notification_modes()

        for mode in ("silent", "visible"):
            with self.subTest(mode=mode):
                result = comparison[mode]
                self.assertEqual(result["registered_risk_ids"], [])
                self.assertEqual(result["actual_risk_ids"], [])
                self.assertEqual(result["prompted_risk_ids"], [])
                self.assertEqual(result["suppressed_duplicate_count"], 0)
                self.assertEqual(result["interruption_count"], 0)
                self.assertEqual(result["missed_risk_ids"], [])
                self.assertEqual(result["unregistered_risk_ids"], [])


class BackgroundDuplicateAlertTests(unittest.TestCase):
    def test_duplicate_events_produce_only_one_visible_interruption(self):
        result = background_guard.simulate_notifications(
            risk_events=_duplicate_registered_events(), notify=True
        )

        self.assertEqual(result["registered_risk_ids"], ["RISK-UX-001"])
        self.assertEqual(result["prompted_risk_ids"], ["RISK-UX-001"])
        self.assertEqual(result["duplicate_risk_ids"], ["RISK-UX-001"])
        self.assertEqual(result["suppressed_duplicate_count"], 1)
        self.assertEqual(result["interruption_count"], 1)
        self.assertEqual(result["missed_risk_ids"], [])

    def test_silent_duplicates_are_suppressed_but_registered_risk_is_missed(self):
        result = background_guard.simulate_notifications(
            risk_events=_duplicate_registered_events(), notify=False
        )

        self.assertEqual(result["registered_risk_ids"], ["RISK-UX-001"])
        self.assertEqual(result["prompted_risk_ids"], [])
        self.assertEqual(result["suppressed_duplicate_count"], 1)
        self.assertEqual(result["interruption_count"], 0)
        self.assertEqual(result["missed_risk_ids"], ["RISK-UX-001"])
        self.assertEqual(result["unregistered_risk_ids"], [])


class BackgroundUnregisteredRiskTests(unittest.TestCase):
    def test_unregistered_risk_is_missed_even_in_visible_mode(self):
        result = background_guard.simulate_notifications(
            risk_events=[], actual_risk_ids=["RISK-NOT-REGISTERED"], notify=True
        )

        self.assertEqual(result["registered_risk_ids"], [])
        self.assertEqual(result["prompted_risk_ids"], [])
        self.assertEqual(result["interruption_count"], 0)
        self.assertEqual(result["missed_risk_ids"], ["RISK-NOT-REGISTERED"])
        self.assertEqual(result["unregistered_risk_ids"], ["RISK-NOT-REGISTERED"])

    def test_visible_mode_trades_one_interruption_for_fewer_missed_risks(self):
        comparison = background_guard.compare_notification_modes(
            risk_events=_duplicate_registered_events(),
            actual_risk_ids=["RISK-UX-001", "RISK-NOT-REGISTERED"],
        )
        silent = comparison["silent"]
        visible = comparison["visible"]

        self.assertEqual(silent["interruption_count"], 0)
        self.assertEqual(
            silent["missed_risk_ids"], ["RISK-UX-001", "RISK-NOT-REGISTERED"]
        )
        self.assertEqual(visible["interruption_count"], 1)
        self.assertEqual(visible["missed_risk_ids"], ["RISK-NOT-REGISTERED"])
        self.assertEqual(visible["unregistered_risk_ids"], ["RISK-NOT-REGISTERED"])
        self.assertEqual(
            visible["interruption_count"] - silent["interruption_count"], 1
        )
        self.assertEqual(
            len(visible["missed_risk_ids"]) - len(silent["missed_risk_ids"]), -1
        )


class BackgroundEdgeDeterminismTests(unittest.TestCase):
    def test_comparison_is_deterministic_and_does_not_mutate_events(self):
        events = _duplicate_registered_events()
        original = copy.deepcopy(events)
        actual_risk_ids = ["RISK-UX-001", "RISK-NOT-REGISTERED"]

        first = background_guard.compare_notification_modes(events, actual_risk_ids)
        second = background_guard.compare_notification_modes(events, actual_risk_ids)

        self.assertEqual(first, second)
        self.assertEqual(events, original)
        self.assertEqual(actual_risk_ids, ["RISK-UX-001", "RISK-NOT-REGISTERED"])


if __name__ == "__main__":
    unittest.main()
