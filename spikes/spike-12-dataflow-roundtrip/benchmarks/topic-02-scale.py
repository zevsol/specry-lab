"""Measure topic 02 round-trip line counts and semantic losses by node scale."""

import json
import sys
from collections import Counter
from collections.abc import Iterable
from pathlib import Path

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from json_multiformat_roundtrip import round_trip

NODE_COUNTS = (10, 100, 1000)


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
                f'      "id": "node-{index:04d}",',
                '      "inputs": [],',
                f'      "label": "节点-{index:04d}",',
                f'      "value": {index}',
                "    }," if index < node_count - 1 else "    }",
            )
        )
    lines.extend(("  ]", "}"))
    return "\n".join(lines) + "\n"


def measure_scale(node_count: int) -> dict:
    source = build_source(node_count)
    result = round_trip(source)
    loss_counts = Counter(difference.code for difference in result.differences)

    return {
        "node_count": node_count,
        "returned_node_count": len(result.document["nodes"]),
        "input_lines": len(source.splitlines()),
        "yaml_lines": len(result.yaml_text.splitlines()),
        "markdown_lines": len(result.markdown_text.splitlines()),
        "output_lines": len(result.json_text.splitlines()),
        "loss_count": len(result.differences),
        "loss_counts_by_code": dict(sorted(loss_counts.items())),
    }


def build_report(node_counts: Iterable[int] = NODE_COUNTS) -> dict:
    return {
        "benchmark": "topic-02-scale",
        "synthetic_input": "json-compatible-node-list",
        "scale_unit": "nodes",
        "round_trip": "JSON -> YAML -> Markdown fenced YAML -> JSON",
        "loss_metric": "semantic differences reported by json_multiformat_roundtrip.compare_semantics",
        "results": [measure_scale(node_count) for node_count in node_counts],
    }


def main() -> None:
    report = build_report()
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
