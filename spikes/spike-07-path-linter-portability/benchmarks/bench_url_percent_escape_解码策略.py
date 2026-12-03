import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from url_percent_escape_解码策略 import (
    decode_url_percent_escapes,
    diagnose_url_percent_escape_path,
)

PATH_COUNTS = (10, 100, 1000)
SYNTHETIC_TEMPLATES = {
    "utf8-multibyte": {
        "candidate": "docs/caf%C3%A9-{index}.txt",
        "expected_decoded": "docs/café-{index}.txt",
    },
    "ascii-space-and-literal-plus": {
        "candidate": "docs/a+b%20c-{index}.txt",
        "expected_decoded": "docs/a+b c-{index}.txt",
    },
    "plain-unicode-unchanged": {
        "candidate": "共享/café-{index}.txt",
        "expected_decoded": "共享/café-{index}.txt",
    },
    "encoded-dot-segment-decoded-only": {
        "candidate": "docs/%2E%2E/guide-{index}.md",
        "expected_decoded": "docs/../guide-{index}.md",
    },
    "double-encoded-separator-one-pass": {
        "candidate": "docs/%252Fguide-{index}.md",
        "expected_decoded": "docs/%2Fguide-{index}.md",
    },
    "non-bmp-and-combining": {
        "candidate": "共享/e%CC%81/%F0%9F%93%81/file-{index}.md",
        "expected_decoded": "共享/é/📁/file-{index}.md",
    },
}
SYNTHETIC_FAMILIES = tuple(SYNTHETIC_TEMPLATES)


def build_synthetic_pair(index: int) -> tuple[str, str]:
    family = SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)]
    templates = SYNTHETIC_TEMPLATES[family]
    return (
        templates["candidate"].format(index=index),
        templates["expected_decoded"].format(index=index),
    )


def generate_decoding_results(path_count: int) -> list[dict[str, object]]:
    results = []
    for index in range(path_count):
        family = SYNTHETIC_FAMILIES[index % len(SYNTHETIC_FAMILIES)]
        candidate, expected_decoded = build_synthetic_pair(index)
        decoded = decode_url_percent_escapes(candidate)
        if decoded != expected_decoded:
            raise AssertionError(
                f"合成路径 {candidate!r} 的解码结果 {decoded!r} "
                f"与模板预期 {expected_decoded!r} 不一致。"
            )
        diagnostics = diagnose_url_percent_escape_path(candidate)
        if diagnostics:
            raise AssertionError(
                f"合成路径 {candidate!r} 产生了非预期诊断 {diagnostics!r}。"
            )
        results.append(
            {
                "index": index,
                "family": family,
                "candidate": candidate,
                "decoded": decoded,
            }
        )
    return results


def results_sha256(results: list[dict[str, object]]) -> str:
    canonical = json.dumps(
        results, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def run_scale(path_count: int) -> dict[str, object]:
    results = generate_decoding_results(path_count)
    family_counts = Counter(result["family"] for result in results)
    changed_path_count = sum(
        result["candidate"] != result["decoded"] for result in results
    )
    return {
        "path_count": path_count,
        "decoding_count": len(results),
        "family_counts": dict(sorted(family_counts.items())),
        "changed_path_count": changed_path_count,
        "unchanged_path_count": len(results) - changed_path_count,
        "percent_escape_count": sum(
            result["candidate"].count("%") for result in results
        ),
        "unique_path_count": len({result["candidate"] for result in results}),
        "results_sha256": results_sha256(results),
    }


def build_report() -> dict[str, object]:
    return {
        "schema_version": 1,
        "benchmark": "url-percent-escape-decoding-scale",
        "topic": "URL percent escape 解码策略",
        "source_function": "decode_url_percent_escapes",
        "validation_function": "diagnose_url_percent_escape_path",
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
