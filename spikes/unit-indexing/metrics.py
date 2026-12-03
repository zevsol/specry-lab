"""唯一性与检索结果的确定性实验指标。"""

from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Tuple


@dataclass(frozen=True)
class UniquenessMetrics:
    object_count: int
    distinct_identifier_count: int
    conflict_object_count: int
    conflict_rate: float
    conflicting_identifiers: Tuple[str, ...]


@dataclass(frozen=True)
class QueryObservation:
    candidates: Tuple[str, ...]
    candidate_scans: int


@dataclass(frozen=True)
class RetrievalMetrics:
    query_count: int
    exact_hit_count: int
    miss_count: int
    ambiguous_query_count: int
    ambiguous_candidate_count: int
    candidate_scan_count: int


def measure_uniqueness(identifiers: Iterable[str]) -> UniquenessMetrics:
    values = tuple(identifiers)
    counts = Counter(values)
    conflicting_identifiers = tuple(
        identifier for identifier, count in counts.items() if count > 1
    )
    conflict_object_count = sum(counts[identifier] for identifier in conflicting_identifiers)
    object_count = len(values)
    conflict_rate = conflict_object_count / object_count if object_count else 0.0
    return UniquenessMetrics(
        object_count=object_count,
        distinct_identifier_count=len(counts),
        conflict_object_count=conflict_object_count,
        conflict_rate=conflict_rate,
        conflicting_identifiers=conflicting_identifiers,
    )


def measure_retrieval(observations: Iterable[QueryObservation]) -> RetrievalMetrics:
    values = tuple(observations)
    if any(observation.candidate_scans < 0 for observation in values):
        raise ValueError("candidate_scans must be non-negative")

    exact_hit_count = sum(len(observation.candidates) == 1 for observation in values)
    miss_count = sum(not observation.candidates for observation in values)
    ambiguous = tuple(
        observation for observation in values if len(observation.candidates) > 1
    )
    return RetrievalMetrics(
        query_count=len(values),
        exact_hit_count=exact_hit_count,
        miss_count=miss_count,
        ambiguous_query_count=len(ambiguous),
        ambiguous_candidate_count=sum(
            len(observation.candidates) for observation in ambiguous
        ),
        candidate_scan_count=sum(
            observation.candidate_scans for observation in values
        ),
    )
