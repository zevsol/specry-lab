import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from windows_drive_与根目录语义 import classify_windows_drive_path

PATH_COUNTS = (10, 100, 1000)
SYNTHETIC_FAMILIES = (
    "drive-absolute",
    "drive-relative",
    "rooted-without-drive",
    "relative",
)
SYNTHETIC_ANCHORS = {
    "drive-absolute": "C:\\",
    "drive-relative": "C:",
    "rooted-without-drive": "\\",
    "relative": "",
}


def build_synthetic_path(index: int) -> str:
    family = SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)]
    return f"{SYNTHETIC_ANCHORS[family]}repo\\docs\\file-{index}.md"


def generate_classification_results(path_count: int) -> list[dict[str, object]]:
    results = []
    for index in range(path_count):
        family = SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)]
        candidate = build_synthetic_path(index)
        result = classify_windows_drive_path(candidate)
        if result["kind"] != family:
            raise AssertionError(
                f"合成路径 {candidate!r} 的分类 {result['kind']!r} "
                f"与模板 {family!r} 不一致。"
            )
        results.append(
            {
                "index": index,
                "family": family,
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
    results = generate_classification_results(path_count)
    kind_counts = Counter(result["kind"] for result in results)
    return {
        "path_count": path_count,
        "classification_count": len(results),
        "kind_counts": dict(sorted(kind_counts.items())),
        "drive_present_count": sum(bool(result["drive"]) for result in results),
        "root_present_count": sum(bool(result["root"]) for result in results),
        "absolute_count": sum(result["is_absolute"] for result in results),
        "results_sha256": results_sha256(results),
    }


def build_report() -> dict[str, object]:
    return {
        "schema_version": 1,
        "benchmark": "windows-drive-root-semantics-scale",
        "topic": "Windows drive 与根目录语义",
        "source_function": "classify_windows_drive_path",
        "scale_unit": "paths",
        "path_counts": list(PATH_COUNTS),
        "synthetic_families": list(SYNTHETIC_FAMILIES),
        "synthetic_anchors": SYNTHETIC_ANCHORS,
        "results": [run_scale(path_count) for path_count in PATH_COUNTS],
    }


def main() -> None:
    print(json.dumps(build_report(), ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
