from pathlib import Path
import runpy

from 引用目标存在性 import validate_document as validate_reference_targets


_REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
_GRAPH_VALIDATOR_PATH = (
    _REPOSITORY_ROOT / "spikes" / "spike-03-decomposer-contract" / "validator.py"
)
_validate_spike_03_document = runpy.run_path(str(_GRAPH_VALIDATOR_PATH))[
    "validate_document"
]


def _validate_dependency_targets(document):
    return [
        diagnostic
        for diagnostic in _validate_spike_03_document(document)
        if diagnostic["code"] == "dangling_reference"
        and diagnostic["path"].startswith("/tasks/")
        and "/dependsOn/" in diagnostic["path"]
    ]


def validate_document(document):
    if not isinstance(document, dict):
        return _validate_spike_03_document(document)
    diagnostics = validate_reference_targets(document)
    diagnostics.extend(_validate_dependency_targets(document))
    diagnostics.sort(key=lambda diagnostic: diagnostic["path"])
    return diagnostics
