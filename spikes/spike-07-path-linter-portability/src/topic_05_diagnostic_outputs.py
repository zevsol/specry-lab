import json
from typing import Any

from url_percent_escape_解码策略 import (
    decode_url_percent_escapes,
    diagnose_url_percent_escape_path,
)


def analyze_path(path: str) -> dict[str, Any]:
    diagnostics = diagnose_url_percent_escape_path(path)
    decoded_path = decode_url_percent_escapes(path) if not diagnostics else None
    return {
        "schema_version": 1,
        "path_syntax": "url-percent-escape-lexical",
        "input_path": path,
        "decoded_path": decoded_path,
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
                        "name": "spike-07-topic-05-path-linter",
                        "rules": [{"id": code} for code in rule_codes],
                    }
                },
                "properties": {
                    "pathSyntax": analysis["path_syntax"],
                    "inputPath": analysis["input_path"],
                    "decodedPath": analysis["decoded_path"],
                },
                "results": results,
            }
        ],
    }
    return json.dumps(
        document, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
