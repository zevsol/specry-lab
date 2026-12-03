import json
from typing import Any

from 混合斜杠规范化 import diagnose_mixed_separator_path, normalize_mixed_separators


def analyze_path(path: str) -> dict[str, Any]:
    diagnostics = diagnose_mixed_separator_path(path)
    normalized_path = normalize_mixed_separators(path) if not diagnostics else None
    return {
        "schema_version": 1,
        "path_syntax": "mixed-separator-lexical",
        "input_path": path,
        "normalized_path": normalized_path,
        "diagnostics": diagnostics,
    }


def render_json_report(path: str) -> str:
    return json.dumps(
        analyze_path(path), ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


def render_sarif_report(path: str) -> str:
    analysis = analyze_path(path)
    diagnostics = analysis["diagnostics"]
    rule_codes = sorted({diagnostic["code"] for diagnostic in diagnostics})
    results = [
        {
            "ruleId": diagnostic["code"],
            "level": "error",
            "message": {"text": diagnostic["message"]},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": diagnostic["path"]},
                        "region": {"charOffset": diagnostic["offset"]},
                    }
                }
            ],
        }
        for diagnostic in diagnostics
    ]
    document = {
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "spike-07-topic-04-path-linter",
                        "rules": [{"id": code} for code in rule_codes],
                    }
                },
                "properties": {
                    "pathSyntax": analysis["path_syntax"],
                    "inputPath": analysis["input_path"],
                    "normalizedPath": analysis["normalized_path"],
                },
                "results": results,
            }
        ],
    }
    return json.dumps(
        document, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
