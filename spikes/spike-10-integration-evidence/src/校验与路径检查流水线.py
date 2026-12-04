import importlib.util
from pathlib import Path, PurePosixPath
import sys


REPO_ROOT = Path(__file__).resolve().parents[3]


def _load_module(name, relative_path):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


_validator = _load_module(
    "_spike_10_document_validator",
    "spikes/spike-03-decomposer-contract/validator.py",
)
_path_linter = _load_module(
    "_spike_10_path_linter",
    "spikes/spike-02-path-linter/path_linter.py",
)


def run_pipeline(request):
    request_diagnostics = []
    for index, entry in enumerate(request["entries"]):
        if entry.get("path") == "":
            location = f"entries[{index}].path"
            request_diagnostics.append(
                {
                    "code": "empty_required_field",
                    "location": location,
                    "message": f"{location}: required field must not be empty.",
                }
            )
    request_diagnostics.sort(
        key=lambda diagnostic: (
            diagnostic["location"],
            diagnostic["code"],
            diagnostic["message"],
        )
    )
    if request_diagnostics:
        return {
            "request_diagnostics": request_diagnostics,
            "document_diagnostics": [],
            "path_diagnostics": [],
        }

    document_diagnostics = _validator.validate_document(request["document"])
    entries = [
        _path_linter.LintEntry(
            PurePosixPath(entry["path"]),
            entry["identifier"],
        )
        for entry in request["entries"]
    ]
    path_diagnostics = _path_linter.lint_entries(
        entries,
        max_path_length=request.get("max_path_length"),
        ambiguous_names=request.get("ambiguous_names", ()),
    )

    return {
        "request_diagnostics": [],
        "document_diagnostics": document_diagnostics,
        "path_diagnostics": [
            {
                "rule_id": diagnostic.rule_id,
                "path": diagnostic.path,
                "explanation": diagnostic.explanation,
                "outcome": diagnostic.outcome,
            }
            for diagnostic in path_diagnostics
        ],
    }
