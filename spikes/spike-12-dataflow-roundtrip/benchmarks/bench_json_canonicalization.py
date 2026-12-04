"""Measure JSON canonicalization over a fixed synthetic scale ladder."""

import json
import sys
import time
from collections.abc import Iterable
from pathlib import Path

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from json_canonicalization import canonicalize

NODE_COUNTS = (10, 100, 1000)
REPETITIONS = 3


def build_source(node_count: int) -> str:
    if node_count < 0:
        raise ValueError("node_count must be non-negative")
    if node_count == 0:
        return '{"nodes":[]}\n'

    lines = ["{", '  "nodes": [']
    for index in range(node_count):
        lines.extend(
            (
                "    {",
                f'      "z": {index},',
                f'      "id": "node-{index:04d}",',
                f'      "label": "节点-{index:04d}",',
                '      "enabled": true',
                "    }," if index < node_count - 1 else "    }",
            )
        )
    lines.extend(("  ]", "}"))
    return "\n".join(lines) + "\n"


def measure_scale(node_count: int) -> dict:
    source = build_source(node_count)
    started = time.perf_counter_ns()
    for _ in range(REPETITIONS):
        output = canonicalize(source)
    elapsed_nanoseconds = time.perf_counter_ns() - started

    return {
        "node_count": node_count,
        "canonicalization_count": REPETITIONS,
        "elapsed_nanoseconds": elapsed_nanoseconds,
        "input_bytes": len(source.encode("utf-8")),
        "input_lines": len(source.splitlines()),
        "output_bytes": len(output.encode("utf-8")),
        "output_lines": len(output.splitlines()),
    }


def build_report(node_counts: Iterable[int] = NODE_COUNTS) -> dict:
    return {
        "benchmark": "json-canonicalization",
        "synthetic_input": "reversed-key-node-list",
        "scale_unit": "nodes",
        "timer": "time.perf_counter_ns",
        "results": [measure_scale(node_count) for node_count in node_counts],
    }


def main() -> None:
    report = build_report()
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
