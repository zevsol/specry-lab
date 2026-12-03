import importlib
import json
import sys
import time
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
load_document = importlib.import_module("alias_深度与展开上限").load_document

SCALE_LADDER = (4, 16, 64)
SOURCE = "<benchmark-alias-depth-and-expansion>"


def alias_expansion_count(alias_depth: int) -> int:
    return alias_depth * (alias_depth + 1) // 2


def synthetic_yaml(alias_depth: int) -> str:
    lines = ["node_0000: &node_0000 {value: ok}"]
    for index in range(1, alias_depth):
        lines.extend(
            (
                f"node_{index:04d}: &node_{index:04d}",
                f"  inner: *node_{index - 1:04d}",
            )
        )
    lines.append(f"root: *node_{alias_depth - 1:04d}")
    return "\n".join(lines) + "\n"


def run_scale(alias_depth: int) -> dict[str, object]:
    yaml_text = synthetic_yaml(alias_depth)
    expansions = alias_expansion_count(alias_depth)
    started_ns = time.perf_counter_ns()
    result = load_document(
        yaml_text,
        SOURCE,
        max_alias_depth=alias_depth,
        max_alias_expansions=expansions,
    )
    elapsed_ns = time.perf_counter_ns() - started_ns

    return {
        "benchmark": "alias-depth-and-expansion-limits",
        "source": SOURCE,
        "alias_chain_length": alias_depth,
        "alias_reference_count": alias_depth,
        "generated_max_alias_depth": alias_depth,
        "generated_alias_expansion_count": expansions,
        "max_alias_depth_limit": alias_depth,
        "max_alias_expansions_limit": expansions,
        "input_bytes": len(yaml_text.encode("utf-8")),
        "valid": result.valid,
        "document_returned": result.document is not None,
        "diagnostic_count": len(result.diagnostics),
        "elapsed_ns": elapsed_ns,
    }


def run_ladder() -> list[dict[str, object]]:
    return [run_scale(scale) for scale in SCALE_LADDER]


def main() -> None:
    for observation in run_ladder():
        print(json.dumps(observation, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
