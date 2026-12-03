import hashlib
import json
from pathlib import Path
import sys
import time

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from posix_dot_segment_归一化 import normalize_posix_dot_segments

SEGMENT_COUNTS = (16, 128, 1024)
SEGMENT_PATTERN = ("a", ".", "b", "..")
REPETITIONS = 200


def build_synthetic_path(segment_count: int) -> str:
    if segment_count <= 0 or segment_count % len(SEGMENT_PATTERN) != 0:
        raise ValueError("segment_count 必须是 Segment 模式长度的正整数倍。")
    return "/".join(
        SEGMENT_PATTERN[index % len(SEGMENT_PATTERN)]
        for index in range(segment_count)
    )


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def run_scale(segment_count: int) -> dict[str, int | str]:
    path = build_synthetic_path(segment_count)
    expected = "/".join(["a"] * (segment_count // len(SEGMENT_PATTERN)))
    normalized = normalize_posix_dot_segments(path)
    if normalized != expected:
        raise AssertionError(
            f"规模 {segment_count} 的归一化结果不符合固定合成输入预期。"
        )
    if normalize_posix_dot_segments(normalized) != normalized:
        raise AssertionError(f"规模 {segment_count} 的归一化结果不具备幂等性。")

    started_ns = time.perf_counter_ns()
    for _ in range(REPETITIONS):
        normalize_posix_dot_segments(path)
    elapsed_ns = time.perf_counter_ns() - started_ns

    return {
        "input_segments": segment_count,
        "input_code_points": len(path),
        "input_sha256": sha256(path),
        "output_segments": len(normalized.split("/")),
        "output_code_points": len(normalized),
        "output_sha256": sha256(normalized),
        "normalizations_completed": REPETITIONS,
        "elapsed_ns": elapsed_ns,
    }


def main() -> None:
    report = {
        "schema_version": 1,
        "topic": "POSIX dot segment 归一化",
        "function": "normalize_posix_dot_segments",
        "python_version": sys.version.split()[0],
        "platform": sys.platform,
        "synthetic_segment_pattern": list(SEGMENT_PATTERN),
        "scale_unit": "input_segments",
        "repetitions_per_scale": REPETITIONS,
        "timer": "time.perf_counter_ns",
        "elapsed_ns_scope": "固定重复调用的总耗时；前置正确性与幂等性检查不计时",
        "results": [run_scale(count) for count in SEGMENT_COUNTS],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
