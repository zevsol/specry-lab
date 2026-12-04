from pathlib import Path
import runpy

from root_object_与_additional_properties import validate_document as validate_root_document


_REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
_GRAPH_VALIDATOR_PATH = (
    _REPOSITORY_ROOT / "spikes" / "spike-03-decomposer-contract" / "validator.py"
)
_validate_graph_document = runpy.run_path(str(_GRAPH_VALIDATOR_PATH))[
    "validate_document"
]


def validate_document(document):
    root_diagnostics = validate_root_document(document)
    if not isinstance(document, dict):
        return root_diagnostics
    return root_diagnostics + _validate_graph_document(document)
