"""drift_probe.py 的单元测试。

覆盖探针只依据显式 Mock 关联能发现的三类问题（过期 / 缺失 / 不一致标记）、缺失关系、
待确认冲突，并**显式证明**未登记的关系不可被探针推断（变更事件未在
``related_marker_ids`` 登记某标记时，探针不因 ``requirement_id`` 的间接关联而反推其脱节）。
"""

import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixture 与 drift_probe 模块。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import drift_probe  # noqa: E402
import fixture  # noqa: E402
from drift_probe import (  # noqa: E402
    Change,
    Conflict,
    Marker,
    ProbeInput,
    from_bundle,
    make_input,
    probe,
    probe_fixture,
)


class DriftedMarkerTests(unittest.TestCase):
    """验证不一致标记（仍 synced 却被变更事件显式登记）能被探针发现。"""

    def test_registered_synced_marker_is_reported_drifted(self):
        result = probe(
            make_input(
                requirements=["REQ-002"],
                markers=[{"id": "IMPL-002", "requirement_id": "REQ-002", "status": "synced"}],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-002", "related_marker_ids": ["IMPL-002"]}
                ],
            )
        )
        self.assertEqual(result["drifted_markers"], ["IMPL-002"])

    def test_stale_marker_referenced_by_change_is_not_drifted(self):
        # 已 stale 的标记不属于「不一致」，归入 stale_markers 而非 drifted_markers。
        result = probe(
            make_input(
                requirements=["REQ-001"],
                markers=[{"id": "IMPL-001", "requirement_id": "REQ-001", "status": "stale"}],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-001", "related_marker_ids": ["IMPL-001"]}
                ],
            )
        )
        self.assertEqual(result["drifted_markers"], [])
        self.assertEqual(result["stale_markers"], ["IMPL-001"])

    def test_missing_marker_referenced_by_change_is_not_drifted(self):
        result = probe(
            make_input(
                requirements=["REQ-001"],
                markers=[{"id": "IMPL-001", "requirement_id": "REQ-001", "status": "missing"}],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-001", "related_marker_ids": ["IMPL-001"]}
                ],
            )
        )
        self.assertEqual(result["drifted_markers"], [])
        self.assertEqual(result["missing_markers"], ["IMPL-001"])

    def test_duplicate_registration_reports_marker_once(self):
        result = probe(
            make_input(
                requirements=["REQ-001"],
                markers=[{"id": "IMPL-001", "requirement_id": "REQ-001", "status": "synced"}],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-001", "related_marker_ids": ["IMPL-001"]},
                    {"id": "CHG-002", "requirement_id": "REQ-001", "related_marker_ids": ["IMPL-001"]},
                ],
            )
        )
        self.assertEqual(result["drifted_markers"], ["IMPL-001"])


class StaleMissingMarkerTests(unittest.TestCase):
    """验证过期（stale）与缺失（missing）标记按状态被归类报告。"""

    def test_stale_markers_reported(self):
        result = probe(
            make_input(
                requirements=["REQ-001", "REQ-002"],
                markers=[
                    {"id": "IMPL-001", "requirement_id": "REQ-001", "status": "stale"},
                    {"id": "IMPL-002", "requirement_id": "REQ-002", "status": "synced"},
                ],
            )
        )
        self.assertEqual(result["stale_markers"], ["IMPL-001"])

    def test_missing_markers_reported(self):
        result = probe(
            make_input(
                requirements=["REQ-003"],
                markers=[{"id": "IMPL-003", "requirement_id": "REQ-003", "status": "missing"}],
            )
        )
        self.assertEqual(result["missing_markers"], ["IMPL-003"])

    def test_status_is_reported_not_inferred(self):
        # 没有任何变更事件登记时，synced 标记既不算漂移也不算过期/缺失。
        result = probe(
            make_input(
                requirements=["REQ-001"],
                markers=[{"id": "IMPL-001", "requirement_id": "REQ-001", "status": "synced"}],
            )
        )
        self.assertEqual(result["drifted_markers"], [])
        self.assertEqual(result["stale_markers"], [])
        self.assertEqual(result["missing_markers"], [])


class MissingRelationTests(unittest.TestCase):
    """验证关联引用不存在的需求 / 标记时被显式报告为 missing_relations。"""

    def test_marker_referencing_unknown_requirement(self):
        result = probe(
            make_input(
                requirements=["REQ-001"],
                markers=[{"id": "IMPL-001", "requirement_id": "REQ-999", "status": "synced"}],
            )
        )
        self.assertIn("REQ-999", result["missing_relations"])

    def test_change_referencing_unknown_requirement(self):
        result = probe(
            make_input(
                requirements=["REQ-001"],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-999", "related_marker_ids": ["IMPL-001"]}
                ],
            )
        )
        self.assertIn("REQ-999", result["missing_relations"])

    def test_change_referencing_unknown_marker(self):
        result = probe(
            make_input(
                requirements=["REQ-001"],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-001", "related_marker_ids": ["IMPL-999"]}
                ],
            )
        )
        self.assertIn("IMPL-999", result["missing_relations"])

    def test_conflict_referencing_unknown_requirement(self):
        result = probe(
            make_input(
                requirements=["REQ-001"],
                conflicts=[{"id": "CONFLICT-001", "requirement_id": "REQ-999"}],
            )
        )
        self.assertIn("REQ-999", result["missing_relations"])

    def test_missing_relations_are_deduplicated(self):
        result = probe(
            make_input(
                requirements=["REQ-001"],
                markers=[{"id": "IMPL-001", "requirement_id": "REQ-999", "status": "synced"}],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-999", "related_marker_ids": []}
                ],
            )
        )
        self.assertEqual(result["missing_relations"], ["REQ-999"])

    def test_no_missing_relations_when_all_resolve(self):
        result = probe_fixture()
        self.assertEqual(result["missing_relations"], [])


class ConflictTests(unittest.TestCase):
    """验证待确认冲突被报告，已解决的冲突不混入。"""

    def test_conflict_needing_confirmation_is_reported(self):
        result = probe(
            make_input(
                requirements=["REQ-002"],
                conflicts=[
                    {
                        "id": "CONFLICT-001",
                        "requirement_id": "REQ-002",
                        "resolution": fixture.RESOLUTION_NEEDS_CONFIRMATION,
                    }
                ],
            )
        )
        self.assertEqual(len(result["conflicts"]), 1)
        self.assertEqual(result["conflicts"][0]["id"], "CONFLICT-001")

    def test_resolved_conflict_is_not_reported(self):
        result = probe(
            make_input(
                requirements=["REQ-002"],
                conflicts=[{"id": "CONFLICT-001", "requirement_id": "REQ-002", "resolution": "resolved"}],
            )
        )
        self.assertEqual(result["conflicts"], [])


class UnregisteredRelationInvisibilityTests(unittest.TestCase):
    """证明未登记的关系不可被探针推断：只信变更事件显式登记的 related_marker_ids。"""

    def test_probe_detects_drift_only_when_marker_is_registered(self):
        result = probe(
            make_input(
                requirements=["REQ-002"],
                markers=[{"id": "IMPL-002", "requirement_id": "REQ-002", "status": "synced"}],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-002", "related_marker_ids": ["IMPL-002"]}
                ],
            )
        )
        self.assertEqual(result["drifted_markers"], ["IMPL-002"])

    def test_probe_does_not_infer_drift_from_implements_link_alone(self):
        # IMPL-002 通过 requirement_id 与 REQ-002 存在 implements 关联，CHG-001 也修改了
        # REQ-002，但未在 related_marker_ids 登记 IMPL-002：探针不反推其脱节。
        result = probe(
            make_input(
                requirements=["REQ-002"],
                markers=[{"id": "IMPL-002", "requirement_id": "REQ-002", "status": "synced"}],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-002", "related_marker_ids": []}
                ],
            )
        )
        self.assertEqual(result["drifted_markers"], [])
        self.assertEqual(result["stale_markers"], [])
        self.assertNotIn("IMPL-002", result["missing_relations"])

    def test_probe_flags_only_registered_marker_among_related_ones(self):
        # 两个标记都实现 REQ-002，但变更只登记了 IMPL-A：IMPL-B 的脱节不可见。
        result = probe(
            make_input(
                requirements=["REQ-002"],
                markers=[
                    {"id": "IMPL-A", "requirement_id": "REQ-002", "status": "synced"},
                    {"id": "IMPL-B", "requirement_id": "REQ-002", "status": "synced"},
                ],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-002", "related_marker_ids": ["IMPL-A"]}
                ],
            )
        )
        self.assertEqual(result["drifted_markers"], ["IMPL-A"])
        self.assertNotIn("IMPL-B", result["drifted_markers"])


class FromBundleTests(unittest.TestCase):
    """验证 from_bundle 只抽取显式关联字段，probe_fixture 暴露 fixture 的刻意不一致。"""

    def test_from_bundle_extracts_explicit_associations(self):
        inp = from_bundle()
        self.assertEqual(set(inp.requirements), {"REQ-001", "REQ-002", "REQ-003"})
        self.assertEqual({m.id for m in inp.markers}, {"IMPL-001", "IMPL-002", "IMPL-003"})
        self.assertEqual({c.id for c in inp.changes}, {"CHG-001"})
        self.assertEqual({c.id for c in inp.conflicts}, {"CONFLICT-001"})

        chg = next(c for c in inp.changes if c.id == "CHG-001")
        self.assertEqual(chg.related_marker_ids, ("IMPL-002",))

    def test_probe_fixture_detects_deliberate_drift(self):
        result = probe_fixture()
        self.assertIn("IMPL-002", result["drifted_markers"])
        self.assertIn("IMPL-003", result["missing_markers"])
        self.assertEqual(result["stale_markers"], [])

    def test_probe_fixture_reports_conflict(self):
        result = probe_fixture()
        self.assertEqual(len(result["conflicts"]), 1)
        self.assertEqual(
            result["conflicts"][0]["resolution"], fixture.RESOLUTION_NEEDS_CONFIRMATION
        )

    def test_from_bundle_accepts_dataclass_objects_via_make_input(self):
        # make_input 与 from_bundle 对相同显式关联应给出相同报告。
        via_bundle = probe(from_bundle())
        via_make = probe(
            make_input(
                requirements=["REQ-001", "REQ-002", "REQ-003"],
                markers=[
                    {"id": "IMPL-001", "requirement_id": "REQ-001", "status": "synced"},
                    {"id": "IMPL-002", "requirement_id": "REQ-002", "status": "synced"},
                    {"id": "IMPL-003", "requirement_id": "REQ-003", "status": "missing"},
                ],
                changes=[
                    {"id": "CHG-001", "requirement_id": "REQ-002", "related_marker_ids": ["IMPL-002"]}
                ],
                conflicts=[
                    {
                        "id": "CONFLICT-001",
                        "requirement_id": "REQ-002",
                        "source_a": "实现标记",
                        "source_b": "修改事件",
                        "summary": "实现标记 IMPL-002 仍为 synced，但修改事件 CHG-001 显示 REQ-002 "
                        "验收标准已修改，标记与事实脱节。",
                        "resolution": fixture.RESOLUTION_NEEDS_CONFIRMATION,
                    }
                ],
            )
        )
        self.assertEqual(via_bundle, via_make)


class DeterminismTests(unittest.TestCase):
    """验证同输入同输出，探针为纯函数、不修改输入。"""

    def test_same_input_yields_identical_report(self):
        self.assertEqual(probe(from_bundle()), probe(from_bundle()))

    def test_probe_does_not_mutate_input(self):
        inp = from_bundle()
        before = (inp.requirements, inp.markers, inp.changes, inp.conflicts)
        probe(inp)
        after = (inp.requirements, inp.markers, inp.changes, inp.conflicts)
        self.assertEqual(before, after)


class NoNetworkTests(unittest.TestCase):
    """验证 drift_probe 源码与运行均不引入网络依赖。"""

    def test_source_has_no_network_imports(self):
        source = Path(drift_probe.__file__).read_text(encoding="utf-8")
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

    def test_operations_do_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：drift_probe 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            probe_fixture()
            probe(
                make_input(
                    requirements=["REQ-001"],
                    markers=[{"id": "IMPL-001", "requirement_id": "REQ-001", "status": "synced"}],
                    changes=[
                        {"id": "CHG-001", "requirement_id": "REQ-001", "related_marker_ids": ["IMPL-001"]}
                    ],
                )
            )


if __name__ == "__main__":
    unittest.main()
