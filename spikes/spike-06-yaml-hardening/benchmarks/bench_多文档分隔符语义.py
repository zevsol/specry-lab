import importlib
import json
import sys
import time
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
load_document = importlib.import_module("多文档分隔符语义").load_document

SCALE_LADDER = (10, 100, 1000)
SOURCE = "<benchmark-multi-document-separator>"


def synthetic_yaml(document_count: int) -> str:
    lines = []
    for index in range(document_count):
        if index:
            lines.append("---")
        lines.extend(
            (
                f"document_{index:04d}:",
                "  template: |",
                "    ---",
                "    ...",
                f"  owner: synthetic-{index:04d}",
            )
        )
    return "\n".join(lines) + "\n"


def run_scale(document_count: int) -> dict[str, object]:
    yaml_text = synthetic_yaml(document_count)
    started_ns = time.perf_counter_ns()
    result = load_document(yaml_text, SOURCE)
    elapsed_ns = time.perf_counter_ns() - started_ns
    diagnostics = result.diagnostics
    first = diagnostics[0] if diagnostics else None
    last = diagnostics[-1] if diagnostics else None

    return {
        "benchmark": "multi-document-separator-semantics",
        "source": SOURCE,
        "generated_document_count": document_count,
        "generated_explicit_separator_count": document_count - 1,
        "generated_block_scalar_marker_count": 2 * document_count,
        "input_bytes": len(yaml_text.encode("utf-8")),
        "valid": result.valid,
        "document_returned": result.document is not None,
        "diagnostic_count": len(diagnostics),
        "first_diagnostic": _diagnostic_summary(first),
        "last_diagnostic": _diagnostic_summary(last),
        "elapsed_ns": elapsed_ns,
    }


def _diagnostic_summary(diagnostic) -> dict[str, object] | None:
    if diagnostic is None:
        return None
    return {
        "code": diagnostic.code,
        "path": diagnostic.path,
        "source": diagnostic.source,
        "line": diagnostic.line,
        "column": diagnostic.column,
    }


def run_ladder() -> list[dict[str, object]]:
    return [run_scale(scale) for scale in SCALE_LADDER]


def main() -> None:
    for observation in run_ladder():
        print(json.dumps(observation, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
