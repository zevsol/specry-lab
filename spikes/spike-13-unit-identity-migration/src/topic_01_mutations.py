import hashlib
import json
import sys

SEED = 130111
OPERATION_COUNT = 12
UNIT_ID = "search"
INITIAL_DISPLAY_NAME = "Search"
INITIAL_SCOPE = "inbox"
TARGET_PROJECT = "spike-13-local"
OPERATION_KINDS = ("rename", "move", "import")
DISPLAY_NAMES = ("Search", "Lookup", "Finder", "Locate")
SCOPES = ("inbox", "archive", "projects/alpha", "projects/beta")
SOURCE_PROJECTS = (
    "synthetic-import-alpha",
    "synthetic-import-beta",
    "synthetic-import-gamma",
    "synthetic-import-delta",
)


def _select(sequence, stream, values):
    material = f"topic-01-v1|{SEED}|{sequence}|{stream}".encode("utf-8")
    digest = hashlib.sha256(material).digest()
    return values[int.from_bytes(digest, "big") % len(values)]


def build_fixture():
    display_name = INITIAL_DISPLAY_NAME
    scope = INITIAL_SCOPE
    operations = []

    for sequence in range(1, OPERATION_COUNT + 1):
        kind = OPERATION_KINDS[(sequence - 1) % len(OPERATION_KINDS)]
        operation = {
            "sequence": sequence,
            "kind": kind,
            "unit_id": UNIT_ID,
        }

        if kind == "rename":
            candidates = tuple(name for name in DISPLAY_NAMES if name != display_name)
            next_name = _select(sequence, "rename", candidates)
            operation.update({
                "from_display_name": display_name,
                "to_display_name": next_name,
            })
            display_name = next_name
        elif kind == "move":
            candidates = tuple(candidate for candidate in SCOPES if candidate != scope)
            next_scope = _select(sequence, "move", candidates)
            operation.update({
                "from_scope": scope,
                "to_scope": next_scope,
            })
            scope = next_scope
        else:
            operation.update({
                "source_project": _select(sequence, "import", SOURCE_PROJECTS),
                "source_unit_id": UNIT_ID,
                "target_project": TARGET_PROJECT,
                "target_unit_id": UNIT_ID,
                "target_display_name": display_name,
                "target_scope": scope,
            })

        operations.append(operation)

    return {
        "schema_version": 1,
        "fixture_id": "topic-01",
        "description": "固定种子的本地合成 rename/move/import 操作序列；只描述操作，不执行迁移。",
        "generator": {
            "algorithm": "sha256(topic-01-v1|seed|sequence|stream)",
            "seed": SEED,
            "operation_count": OPERATION_COUNT,
        },
        "unit": {
            "id": UNIT_ID,
            "identifier": hashlib.sha256(UNIT_ID.encode("utf-8")).hexdigest()[:12],
            "initial_display_name": INITIAL_DISPLAY_NAME,
            "initial_scope": INITIAL_SCOPE,
        },
        "operations": operations,
    }


def render_fixture():
    return json.dumps(
        build_fixture(),
        ensure_ascii=False,
        indent=2,
        sort_keys=True,
    ) + "\n"


def main():
    sys.stdout.write(render_fixture())


if __name__ == "__main__":
    main()
