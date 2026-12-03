import sys
import unittest
from pathlib import Path

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import metrics  # noqa: E402


class UniquenessMetricsTests(unittest.TestCase):
    def test_unique_identifiers_have_no_conflicts(self):
        result = metrics.measure_uniqueness(("scope#001", "scope#002"))

        self.assertEqual(result.object_count, 2)
        self.assertEqual(result.distinct_identifier_count, 2)
        self.assertEqual(result.conflict_object_count, 0)
        self.assertEqual(result.conflict_rate, 0.0)
        self.assertEqual(result.conflicting_identifiers, ())

    def test_conflict_rate_counts_objects_in_all_conflicting_groups(self):
        result = metrics.measure_uniqueness(
            identifier for identifier in ("shared", "shared", "Ｓｈａｒｅｄ", "Ｓｈａｒｅｄ", "unique", "shared")
        )

        self.assertEqual(result.object_count, 6)
        self.assertEqual(result.distinct_identifier_count, 3)
        self.assertEqual(result.conflict_object_count, 5)
        self.assertAlmostEqual(result.conflict_rate, 5 / 6)
        self.assertEqual(result.conflicting_identifiers, ("shared", "Ｓｈａｒｅｄ"))

    def test_empty_identifiers_have_zero_rate(self):
        self.assertEqual(
            metrics.measure_uniqueness(()),
            metrics.UniquenessMetrics(
                object_count=0,
                distinct_identifier_count=0,
                conflict_object_count=0,
                conflict_rate=0.0,
                conflicting_identifiers=(),
            ),
        )


class RetrievalMetricsTests(unittest.TestCase):
    def test_summarizes_exact_hits_misses_ambiguity_and_scans(self):
        observations = (
            metrics.QueryObservation(candidates=("unit-1",), candidate_scans=4),
            metrics.QueryObservation(candidates=(), candidate_scans=3),
            metrics.QueryObservation(
                candidates=("unit-2", "unit-3"), candidate_scans=5
            ),
            metrics.QueryObservation(
                candidates=("unit-4", "unit-5", "unit-6"), candidate_scans=7
            ),
        )

        result = metrics.measure_retrieval(observations)

        self.assertEqual(result.query_count, 4)
        self.assertEqual(result.exact_hit_count, 1)
        self.assertEqual(result.miss_count, 1)
        self.assertEqual(result.ambiguous_query_count, 2)
        self.assertEqual(result.ambiguous_candidate_count, 5)
        self.assertEqual(result.candidate_scan_count, 19)

    def test_candidate_scans_are_observed_work_not_candidate_count(self):
        result = metrics.measure_retrieval(
            (
                metrics.QueryObservation(candidates=("only",), candidate_scans=8),
                metrics.QueryObservation(candidates=(), candidate_scans=2),
            )
        )

        self.assertEqual(result.exact_hit_count, 1)
        self.assertEqual(result.candidate_scan_count, 10)

    def test_empty_queries_have_zero_counts(self):
        self.assertEqual(
            metrics.measure_retrieval(()),
            metrics.RetrievalMetrics(
                query_count=0,
                exact_hit_count=0,
                miss_count=0,
                ambiguous_query_count=0,
                ambiguous_candidate_count=0,
                candidate_scan_count=0,
            ),
        )

    def test_negative_candidate_scans_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "candidate_scans"):
            metrics.measure_retrieval(
                (metrics.QueryObservation(candidates=(), candidate_scans=-1),)
            )


if __name__ == "__main__":
    unittest.main()
