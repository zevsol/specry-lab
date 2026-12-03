from pathlib import Path
import runpy

from unit_id_全局唯一性 import validate_document as validate_unique_unit_ids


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
    if not isinstance(document, dict):
        return _validate_spike_03_document(document)
    diagnostics = validate_unique_unit_ids(document)
    diagnostics.extend(_validate_graph_targets(document))
    diagnostics.sort(key=lambda diagnostic: diagnostic["path"])
    return diagnostics
