import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from unc_网络路径识别 import diagnose_unc_path, recognize_unc_path

PATH_COUNTS = (10, 100, 1000)
SYNTHETIC_TEMPLATES = {
    "unc-share-root": "\\\\server\\share-{index}",
    "unc-with-remainder": "\\\\server\\share\\docs\\guide-{index}.md",
    "unc-case-and-unicode-preserved": "\\\\Server\\共享\\目录\\café-{index}.txt",
    "unc-punctuation-in-anchor": (
        "\\\\file-server01\\team.share\\drafts\\guide-{index}.md"
    ),
}
SYNTHETIC_FAMILIES = tuple(SYNTHETIC_TEMPLATES)


def build_synthetic_path(index: int) -> str:
    family = SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)]
    return SYNTHETIC_TEMPLATES[family].format(index=index)


def generate_recognition_results(path_count: int) -> list[dict[str, object]]:
    results = []
    for index in range(path_count):
        family = SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)]
        candidate = build_synthetic_path(index)
        result = recognize_unc_path(candidate)
        expected_kind = "unc-share-root" if family == "unc-share-root" else "unc-path"
        if result["kind"] != expected_kind:
            raise AssertionError(
                f"合成路径 {candidate!r} 的分类 {result['kind']!r} "
                f"与模板 {family!r} 不一致。"
            )
        diagnostics = diagnose_unc_path(candidate)
        if diagnostics:
            raise AssertionError(
                f"合成路径 {candidate!r} 产生了非预期诊断 {diagnostics!r}。"
            )
        reconstructed = result["anchor"]
        if result["remainder"]:
            reconstructed += "\\" + result["remainder"]
        if reconstructed != candidate:
            raise AssertionError(f"合成路径 {candidate!r} 无法从识别结果精确重建。")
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
    results = generate_recognition_results(path_count)
    family_counts = Counter(result["family"] for result in results)
    kind_counts = Counter(result["kind"] for result in results)
    return {
        "path_count": path_count,
        "recognition_count": len(results),
        "family_counts": dict(sorted(family_counts.items())),
        "kind_counts": dict(sorted(kind_counts.items())),
        "absolute_count": sum(bool(result["is_absolute"]) for result in results),
        "remainder_present_count": sum(bool(result["remainder"]) for result in results),
        "unique_path_count": len({result["candidate"] for result in results}),
        "results_sha256": results_sha256(results),
    }


def build_report() -> dict[str, object]:
    return {
        "schema_version": 1,
        "benchmark": "unc-network-path-recognition-scale",
        "topic": "UNC 网络路径识别",
        "source_function": "recognize_unc_path",
        "validation_function": "diagnose_unc_path",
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
