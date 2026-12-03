import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator


FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "fixtures"
    / "topic-04-vertical-migration.json"
)
COLLECTIONS = ("ideas", "architecture", "flows", "tasks")


def load_fixture():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        return json.load(fixture_file)


def _pointer(parts):
    return "".join(
        "/" + str(part).replace("~", "~0").replace("/", "~1") for part in parts
    )


def schema_diagnostics(fixture, stage, document):
    Draft202012Validator.check_schema(fixture["schema"])
    schema = {
        "$schema": fixture["schema"]["$schema"],
        "$defs": fixture["schema"]["$defs"],
        "$ref": f"#/$defs/{stage}Document",
    }
    errors = sorted(
        Draft202012Validator(schema).iter_errors(document),
        key=lambda error: (
            _pointer(error.absolute_path),
            str(error.validator),
            error.message,
        ),
    )
    return [
        {
            "keyword": error.validator,
            "path": _pointer(error.absolute_path),
            "message": error.message,
        }
        for error in errors
    ]


def migrate(document, steps):
    migrated = copy.deepcopy(document)
    for step in steps:
        if step["op"] != "rename_field":
            raise ValueError(f"Unsupported migration operation: {step['op']}")
        for record in migrated[step["collection"]]:
            record[step["to"]] = record.pop(step["from"])
    return migrated


def graph_snapshot(document, checks, stage):
    critical_ids = {
        collection: [record["id"] for record in document[collection]]
        for collection in COLLECTIONS
    }
    edges = []
    diagnostics = []
    for check in checks:
        collection = check["collection"]
        reference_field = check["referenceFields"][stage]
        target_ids = set(critical_ids[check["targetCollection"]])
        for record_index, record in enumerate(document[collection]):
            for reference_index, target in enumerate(record.get(reference_field, [])):
                edges.append(
                    {
                        "relation": check["id"],
                        "from": record["id"],
                        "to": target,
                    }
                )
                if target not in target_ids:
                    diagnostics.append(
                        {
                            "code": "dangling_reference",
                            "path": _pointer(
                                [
                                    collection,
                                    record_index,
                                    reference_field,
                                    reference_index,
                                ]
                            ),
                            "message": (
                                f"图检查 {check['id']} 的引用目标 {target} 不存在。"
                            ),
                        }
                    )
    return {
        "criticalIds": critical_ids,
        "edges": edges,
        "diagnostics": diagnostics,
    }
