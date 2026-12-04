from pathlib import Path
import runpy

from 嵌套必填字段 import validate_document as validate_nested_document


_REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
_GRAPH_VALIDATOR_PATH = (
    _REPOSITORY_ROOT / "spikes" / "spike-03-decomposer-contract" / "validator.py"
)
_validate_spike_03_document = runpy.run_path(str(_GRAPH_VALIDATOR_PATH))[
    "validate_document"
]


def _validate_graph_targets(document):
    return [
        diagnostic
        for diagnostic in _validate_spike_03_document(document)
        if diagnostic["code"] == "dangling_reference"
    ]


def validate_document(document):
    diagnostics = validate_nested_document(document)
    if not isinstance(document, dict):
        return diagnostics
    diagnostics.extend(_validate_graph_targets(document))
    diagnostics.sort(key=lambda diagnostic: diagnostic["path"])
    return diagnostics
