"""fixtures.py 的单元测试：验证基线稳定、确定且不访问网络。"""

import importlib
import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixtures 模块。
_TOPOLOGY_LAB = Path(__file__).resolve().parents[1]
if str(_TOPOLOGY_LAB) not in sys.path:
    sys.path.insert(0, str(_TOPOLOGY_LAB))

import fixtures  # noqa: E402


class FixtureStabilityTests(unittest.TestCase):
    """验证 fixture 每次构建得到内容一致且相互独立的对象。"""

    def test_requirement_is_version_tagged_and_stable(self):
        first = fixtures.build_requirement()
        second = fixtures.build_requirement()

        self.assertEqual(first, second)
        self.assertIsNot(first, second)
        self.assertEqual(first.version, fixtures.FIXTURE_VERSION)
        self.assertTrue(first.id)
        self.assertTrue(first.title)
        self.assertTrue(first.description)
        self.assertGreater(len(first.acceptance_criteria), 0)

    def test_action_table_is_stable_and_ordered(self):
        first = fixtures.build_action_table()
        second = fixtures.build_action_table()

        self.assertEqual(first, second)
        names = [action.name for action in first]
        self.assertEqual(names, [action.name for action in second])

    def test_action_table_covers_state_branch_and_failure(self):
        kinds = {action.kind for action in fixtures.build_action_table()}
        self.assertIn("state", kinds)
        self.assertIn("branch", kinds)
        self.assertIn("failure", kinds)

    def test_sample_inputs_include_failure_cases(self):
        samples = fixtures.build_sample_inputs()
        self.assertTrue(any(sample.should_fail for sample in samples))
        self.assertTrue(all(sample.expected_kind for sample in samples))

    def test_fresh_state_is_independent(self):
        first = fixtures.fresh_state()
        second = fixtures.fresh_state()

        first.set("key", "value")
        self.assertTrue(first.has("key"))
        self.assertFalse(second.has("key"))
        self.assertEqual(second.snapshot(), {})

    def test_mock_state_methods(self):
        state = fixtures.fresh_state()
        self.assertIsNone(state.get("missing"))
        self.assertEqual(state.get("missing", "fallback"), "fallback")

        state.update({"a": 1, "b": 2}).set("c", 3)
        self.assertEqual(state.snapshot(), {"a": 1, "b": 2, "c": 3})

        state.reset()
        self.assertEqual(state.snapshot(), {})

    def test_serialization_is_deterministic(self):
        def dump(bundle):
            return json.dumps(
                {
                    "requirement": bundle["requirement"].as_dict(),
                    "actions": [a.as_dict() for a in bundle["actions"]],
                    "samples": [s.as_dict() for s in bundle["samples"]],
                },
                sort_keys=True,
            )

        self.assertEqual(
            dump(fixtures.build_fixture_bundle()),
            dump(fixtures.build_fixture_bundle()),
        )


class FixtureNoNetworkTests(unittest.TestCase):
    """验证 fixture 源码不引入网络依赖，且构建过程不产生任何网络调用。"""

    def test_source_has_no_network_imports(self):
        source = Path(fixtures.__file__).read_text(encoding="utf-8")
        forbidden = ("import socket", "import urllib", "import http",
                     "import requests", "urlopen", "socket.socket")
        for token in forbidden:
            self.assertNotIn(token, source)

    def test_building_fixtures_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：fixture 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            bundle = fixtures.build_fixture_bundle()
            self.assertEqual(bundle["version"], fixtures.FIXTURE_VERSION)
            self.assertIsNotNone(bundle["requirement"])
            self.assertIsNotNone(bundle["actions"])
            self.assertIsNotNone(bundle["samples"])
            self.assertEqual(bundle["state"].snapshot(), {})

    def test_module_import_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：fixture 导入不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            reloaded = importlib.reload(fixtures)
            self.assertEqual(reloaded.FIXTURE_VERSION, fixtures.FIXTURE_VERSION)
            self.assertEqual(reloaded.build_requirement(), fixtures.build_requirement())


if __name__ == "__main__":
    unittest.main()
