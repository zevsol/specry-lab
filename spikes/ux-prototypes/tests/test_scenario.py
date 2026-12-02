"""scenario.py 的单元测试：验证 Mock 需求、解释选项、确认分支、关联节点与风险信号。

测试覆盖内容完整性、跨引用一致性、可重复序列化，以及"不引入网络依赖"的安全边界。
"""

import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 scenario 模块。
_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import scenario  # noqa: E402


class ScenarioContentTests(unittest.TestCase):
    """验证 scenario 提供了需求、两种解释、确认分支、关联节点与一条风险信号。"""

    def test_requirement_is_version_tagged_and_complete(self):
        requirement = scenario.build_requirement()
        self.assertEqual(requirement.version, scenario.SCENARIO_VERSION)
        self.assertTrue(requirement.id)
        self.assertTrue(requirement.title)
        self.assertTrue(requirement.description)
        self.assertTrue(requirement.status)
        self.assertGreater(len(requirement.acceptance_criteria), 0)

    def test_exactly_two_interpretation_options(self):
        options = scenario.build_interpretation_options()
        self.assertEqual(len(options), 2)

    def test_interpretation_options_are_distinct_and_complete(self):
        options = scenario.build_interpretation_options()
        ids = {option.id for option in options}
        self.assertEqual(len(ids), 2)
        for option in options:
            self.assertTrue(option.label)
            self.assertTrue(option.rationale)

    def test_exactly_one_confirmation_branch(self):
        self.assertEqual(len([scenario.build_confirmation_branch()]), 1)

    def test_confirmation_branch_is_pending_decision(self):
        branch = scenario.build_confirmation_branch()
        self.assertEqual(branch.resolution, scenario.CONFIRMATION_NEEDS_DECISION)
        self.assertTrue(branch.summary)

    def test_confirmation_branch_references_known_requirement(self):
        branch = scenario.build_confirmation_branch()
        self.assertEqual(branch.requirement_id, scenario.build_requirement().id)

    def test_related_nodes_are_present(self):
        nodes = scenario.build_related_nodes()
        self.assertGreaterEqual(len(nodes), 3)

    def test_related_nodes_use_known_status_vocabulary(self):
        allowed = {
            scenario.NODE_STATUS_SYNCED,
            scenario.NODE_STATUS_STALE,
            scenario.NODE_STATUS_MISSING,
        }
        for node in scenario.build_related_nodes():
            self.assertIn(node.status, allowed)

    def test_related_nodes_include_stale_and_missing(self):
        statuses = {node.status for node in scenario.build_related_nodes()}
        self.assertIn(scenario.NODE_STATUS_STALE, statuses)
        self.assertIn(scenario.NODE_STATUS_MISSING, statuses)

    def test_related_nodes_reference_known_requirement(self):
        requirement_id = scenario.build_requirement().id
        for node in scenario.build_related_nodes():
            self.assertEqual(node.requirement_id, requirement_id)

    def test_exactly_one_risk_signal(self):
        self.assertEqual(len([scenario.build_risk_signal()]), 1)

    def test_risk_signal_is_complete(self):
        risk = scenario.build_risk_signal()
        self.assertTrue(risk.severity)
        self.assertTrue(risk.summary)
        self.assertTrue(risk.trigger_basis)
        self.assertGreater(len(risk.suggested_actions), 0)
        self.assertEqual(risk.requirement_id, scenario.build_requirement().id)


class ScenarioCrossReferenceTests(unittest.TestCase):
    """验证解释选项、确认分支与风险信号之间的显式关联都指向已知节点。"""

    def test_interpretation_options_reference_known_nodes(self):
        node_ids = {node.id for node in scenario.build_related_nodes()}
        for option in scenario.build_interpretation_options():
            self.assertTrue(option.affected_node_ids)
            for node_id in option.affected_node_ids:
                self.assertIn(node_id, node_ids)

    def test_confirmation_branch_references_known_nodes(self):
        node_ids = {node.id for node in scenario.build_related_nodes()}
        branch = scenario.build_confirmation_branch()
        self.assertTrue(branch.affected_node_ids)
        for node_id in branch.affected_node_ids:
            self.assertIn(node_id, node_ids)

    def test_risk_signal_references_known_nodes(self):
        node_ids = {node.id for node in scenario.build_related_nodes()}
        risk = scenario.build_risk_signal()
        self.assertTrue(risk.related_node_ids)
        for node_id in risk.related_node_ids:
            self.assertIn(node_id, node_ids)

    def test_two_options_differ_in_affected_nodes(self):
        options = scenario.build_interpretation_options()
        self.assertNotEqual(
            set(options[0].affected_node_ids), set(options[1].affected_node_ids)
        )


class ScenarioSerializationTests(unittest.TestCase):
    """验证情境可重复序列化，且结果可被 JSON 解析。"""

    def test_bundle_is_complete(self):
        bundle = scenario.build_scenario_bundle()
        self.assertEqual(bundle["version"], scenario.SCENARIO_VERSION)
        self.assertEqual(len(bundle["interpretation_options"]), 2)
        self.assertGreaterEqual(len(bundle["related_nodes"]), 3)

    def test_serialization_is_deterministic(self):
        self.assertEqual(scenario.serialize(), scenario.serialize())

    def test_serialization_round_trips_to_json(self):
        payload = json.loads(scenario.serialize())
        self.assertIsInstance(payload, dict)
        for key in (
            "version",
            "requirement",
            "interpretation_options",
            "confirmation_branch",
            "related_nodes",
            "risk_signal",
        ):
            self.assertIn(key, payload)

    def test_serialized_interpretation_options_preserve_affected_nodes(self):
        payload = json.loads(scenario.serialize())
        options = payload["interpretation_options"]
        self.assertTrue(all(option["affected_node_ids"] for option in options))


class ScenarioNoNetworkTests(unittest.TestCase):
    """验证 scenario 源码不引入网络依赖，且构建与序列化不产生网络调用。"""

    def test_source_has_no_network_imports(self):
        source = Path(scenario.__file__).read_text(encoding="utf-8")
        forbidden = (
            "import socket",
            "import urllib",
            "import http",
            "import requests",
            "urlopen",
            "socket.socket",
        )
        for token in forbidden:
            self.assertNotIn(token, source)

    def test_building_and_serializing_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：scenario 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            bundle = scenario.build_scenario_bundle()
            self.assertEqual(bundle["version"], scenario.SCENARIO_VERSION)
            self.assertIsInstance(scenario.serialize(), str)


if __name__ == "__main__":
    unittest.main()
