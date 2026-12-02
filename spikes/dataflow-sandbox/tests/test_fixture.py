"""fixture.py 的单元测试：验证需求事实、实现状态、修改事件、冲突记录与可重复序列化。"""

import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixture 模块。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import fixture  # noqa: E402


class FixtureContentTests(unittest.TestCase):
    """验证 fixture 提供了需求事实、实现状态、修改事件与一条冲突记录。"""

    def test_facts_are_version_tagged_and_stable(self):
        first = fixture.build_requirement_facts()
        second = fixture.build_requirement_facts()

        self.assertEqual(first, second)
        self.assertIsNot(first, second)
        self.assertGreaterEqual(len(first), 3)
        for fact in first:
            self.assertEqual(fact.version, fixture.FIXTURE_VERSION)
            self.assertTrue(fact.id)
            self.assertTrue(fact.title)
            self.assertTrue(fact.description)
            self.assertGreater(len(fact.acceptance_criteria), 0)

    def test_markers_use_known_status_vocabulary(self):
        allowed = {
            fixture.STATUS_SYNCED,
            fixture.STATUS_STALE,
            fixture.STATUS_MISSING,
        }
        for marker in fixture.build_implementation_markers():
            self.assertIn(marker.status, allowed)

    def test_markers_include_synced_and_missing(self):
        statuses = {marker.status for marker in fixture.build_implementation_markers()}
        self.assertIn(fixture.STATUS_SYNCED, statuses)
        self.assertIn(fixture.STATUS_MISSING, statuses)

    def test_markers_reference_known_facts(self):
        fact_ids = {fact.id for fact in fixture.build_requirement_facts()}
        for marker in fixture.build_implementation_markers():
            self.assertIn(marker.requirement_id, fact_ids)

    def test_deliberate_inconsistency_is_present(self):
        markers = fixture.build_implementation_markers()
        stale_like = [
            marker
            for marker in markers
            if marker.status == fixture.STATUS_SYNCED and "未更新" in marker.note
        ]
        self.assertEqual(len(stale_like), 1)
        self.assertEqual(stale_like[0].id, "IMPL-002")

    def test_exactly_one_change_event(self):
        events = fixture.build_change_events()
        self.assertEqual(len(events), 1)

    def test_change_event_carries_explicit_marker_relation(self):
        event = fixture.build_change_events()[0]
        self.assertTrue(event.related_marker_ids)
        marker_ids = {marker.id for marker in fixture.build_implementation_markers()}
        for marker_id in event.related_marker_ids:
            self.assertIn(marker_id, marker_ids)

    def test_exactly_one_conflict_record(self):
        conflicts = fixture.build_conflicts()
        self.assertEqual(len(conflicts), 1)

    def test_conflict_is_marked_needs_confirmation(self):
        conflict = fixture.build_conflicts()[0]
        self.assertEqual(conflict.resolution, fixture.RESOLUTION_NEEDS_CONFIRMATION)
        self.assertTrue(conflict.source_a)
        self.assertTrue(conflict.source_b)
        self.assertTrue(conflict.summary)


class FixtureSerializationTests(unittest.TestCase):
    """验证 fixture 可重复序列化，且结果可被 JSON 解析。"""

    def test_bundle_is_complete(self):
        bundle = fixture.build_fixture_bundle()
        self.assertEqual(bundle["version"], fixture.FIXTURE_VERSION)
        self.assertGreaterEqual(len(bundle["requirement_facts"]), 3)
        self.assertGreaterEqual(len(bundle["implementation_markers"]), 3)
        self.assertEqual(len(bundle["change_events"]), 1)
        self.assertEqual(len(bundle["conflicts"]), 1)

    def test_serialization_is_deterministic(self):
        self.assertEqual(fixture.serialize(), fixture.serialize())

    def test_serialization_round_trips_to_json(self):
        payload = json.loads(fixture.serialize())
        self.assertIsInstance(payload, dict)
        for key in (
            "version",
            "requirement_facts",
            "implementation_markers",
            "change_events",
            "conflicts",
        ):
            self.assertIn(key, payload)

    def test_serialized_facts_preserve_acceptance_criteria(self):
        payload = json.loads(fixture.serialize())
        facts = payload["requirement_facts"]
        self.assertTrue(all(fact["acceptance_criteria"] for fact in facts))


class FixtureNoNetworkTests(unittest.TestCase):
    """验证 fixture 源码不引入网络依赖，且构建与序列化不产生网络调用。"""

    def test_source_has_no_network_imports(self):
        source = Path(fixture.__file__).read_text(encoding="utf-8")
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
            raise AssertionError("网络访问被禁止：fixture 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            bundle = fixture.build_fixture_bundle()
            self.assertEqual(bundle["version"], fixture.FIXTURE_VERSION)
            self.assertIsInstance(fixture.serialize(), str)


if __name__ == "__main__":
    unittest.main()
