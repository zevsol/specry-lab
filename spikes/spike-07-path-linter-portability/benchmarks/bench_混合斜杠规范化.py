import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 混合斜杠规范化 import normalize_mixed_separators

PATH_COUNTS = (10, 100, 1000)
SYNTHETIC_TEMPLATES = {
    "mixed-relative": {
        "candidate": "docs\\draft/guide-{index}.md",
        "expected_normalized": "docs/draft/guide-{index}.md",
    },
    "uniform-posix-unchanged": {
        "candidate": "docs/guide-{index}.md",
        "expected_normalized": "docs/guide-{index}.md",
    },
    "uniform-backslash": {
        "candidate": "docs\\guide-{index}.md",
        "expected_normalized": "docs/guide-{index}.md",
    },
    "windows-drive-mixed": {
        "candidate": "C:\\repo/docs\\guide-{index}.md",
        "expected_normalized": "C:/repo/docs/guide-{index}.md",
    },
    "unc-mixed": {
        "candidate": "\\\\server\\share/repo\\guide-{index}.md",
        "expected_normalized": "//server/share/repo/guide-{index}.md",
    },
    "unicode-and-repeated-separator-preserved": {
        "candidate": "共享\\草稿//café-{index}.md",
        "expected_normalized": "共享/草稿//café-{index}.md",
    },
}
SYNTHETIC_FAMILIES = tuple(SYNTHETIC_TEMPLATES)


def build_synthetic_pair(index: int) -> tuple[str, str]:
    family = SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)]
    templates = SYNTHETIC_TEMPLATES[family]
    return (
        templates["candidate"].format(index=index),
        templates["expected_normalized"].format(index=index),
    )


def generate_normalization_results(path_count: int) -> list[dict[str, object]]:
    results = []
    for index in range(path_count):
        family = SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)]
        candidate, expected_normalized = build_synthetic_pair(index)
        normalized = normalize_mixed_separators(candidate)
        if normalized != expected_normalized:
            raise AssertionError(
                f"合成路径 {candidate!r} 的规范化结果 {normalized!r} "
                f"与模板预期 {expected_normalized!r} 不一致。"
            )
        if normalize_mixed_separators(normalized) != normalized:
            raise AssertionError(f"合成路径 {candidate!r} 的规范化结果不具备幂等性。")
        if len(normalized) != len(candidate):
            raise AssertionError(f"合成路径 {candidate!r} 的规范化结果改变了长度。")
        results.append(
            {
                "index": index,
                "family": family,
                "candidate": candidate,
                "normalized": normalized,
            }
        )
    return results


def results_sha256(results: list[dict[str, object]]) -> str:
    canonical = json.dumps(
        results, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def run_scale(path_count: int) -> dict[str, object]:
    results = generate_normalization_results(path_count)
    family_counts = Counter(result["family"] for result in results)
    changed_path_count = sum(
        result["candidate"] != result["normalized"] for result in results
    )
    return {
        "path_count": path_count,
        "normalization_count": len(results),
        "family_counts": dict(sorted(family_counts.items())),
        "changed_path_count": changed_path_count,
        "unchanged_path_count": len(results) - changed_path_count,
        "backslash_replacement_count": sum(
            result["candidate"].count("\\") for result in results
        ),
        "unique_path_count": len({result["candidate"] for result in results}),
        "results_sha256": results_sha256(results),
    }


def build_report() -> dict[str, object]:
    return {
        "schema_version": 1,
        "benchmark": "mixed-separator-normalization-scale",
        "topic": "混合斜杠规范化",
        "source_function": "normalize_mixed_separators",
        "scale_unit": "paths",
        "path_counts": list(PATH_COUNTS),
        "synthetic_families": list(SYNTHETIC_FAMILIES),
        "synthetic_templates": SYNTHETIC_TEMPLATES,
        "results": [run_scale(path_count) for path_count in PATH_COUNTS],
    }


def main() -> None:
    print(json.dumps(build_report(), ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
