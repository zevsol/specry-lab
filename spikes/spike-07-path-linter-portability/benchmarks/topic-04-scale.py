import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_04_repository_boundary import classify_mixed_separator_repository_path

PATH_COUNTS = (10, 100, 1000)
REPOSITORY_ROOT = "/synthetic/work/repo"
SYNTHETIC_FAMILIES = (
    "within_root",
    "dot_segments_within_root",
    "parent_directory_escape",
    "similar_prefix_sibling",
)


def build_synthetic_path(index: int) -> str:
    family = SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)]
    if family == "within_root":
        return rf"{REPOSITORY_ROOT}\docs/file-{index}.md"
    if family == "dot_segments_within_root":
        return rf"{REPOSITORY_ROOT}\docs/./draft-{index}\../file-{index}.md"
    if family == "parent_directory_escape":
        return rf"{REPOSITORY_ROOT}\../outside-{index}.md"
    return rf"{REPOSITORY_ROOT}-other\file-{index}.md"


def generate_linter_results(path_count: int) -> list[dict[str, object]]:
    results = []
    for index in range(path_count):
        candidate = build_synthetic_path(index)
        result = classify_mixed_separator_repository_path(REPOSITORY_ROOT, candidate)
        results.append(
            {
                "index": index,
                "family": SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)],
                "candidate": candidate,
                **result,
            }
        )
    return results


def results_sha256(results: list[dict[str, object]]) -> str:
    canonical = json.dumps(
        results, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def run_scale(path_count: int) -> dict[str, object]:
    results = generate_linter_results(path_count)
    decision_counts = Counter(result["decision"] for result in results)
    reason_counts = Counter(result["reason"] for result in results)
    return {
        "path_count": path_count,
        "linter_result_count": len(results),
        "decision_counts": dict(sorted(decision_counts.items())),
        "reason_counts": dict(sorted(reason_counts.items())),
        "results_sha256": results_sha256(results),
    }


def build_report() -> dict[str, object]:
    return {
        "schema_version": 1,
        "benchmark": "topic-04-scale",
        "source_function": "classify_mixed_separator_repository_path",
        "repository_root": REPOSITORY_ROOT,
        "scale_unit": "paths",
        "path_counts": list(PATH_COUNTS),
        "synthetic_families": list(SYNTHETIC_FAMILIES),
        "results": [run_scale(path_count) for path_count in PATH_COUNTS],
    }


def main() -> None:
    print(json.dumps(build_report(), ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
