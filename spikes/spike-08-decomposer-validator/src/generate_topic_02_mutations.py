import argparse
import copy
import json
from pathlib import Path
import random

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_DIR.parents[1]
BASE_FIXTURE = SPIKE_DIR / "fixtures" / "嵌套必填字段-valid.json"
OUTPUT_FIXTURE = SPIKE_DIR / "fixtures" / "mutations" / "topic-02.json"
SEED = 80211
TARGETS = (
    (("ideas", 0, "statement"), "string"),
    (("architecture", 0, "ideaRefs"), "array"),
    (("flows", 0, "description"), "string"),
    (("tasks", 0, "assertions"), "array"),
    (("tasks", 0, "assertions", 0, "expected"), "string"),
)
TYPE_REPLACEMENTS = (
    ("null", None),
    ("boolean", False),
    ("number", 17),
    ("string", "synthetic-type-mutation"),
    ("array", ["synthetic-type-mutation"]),
    ("object", {"synthetic": "type-mutation"}),
)


def _resolve(document, path):
    value = document
    for part in path:
        value = value[part]
    return value


def _pointer(path):
    return "".join(
        "/" + str(part).replace("~", "~0").replace("/", "~1") for part in path
    )


def _slug(path):
    return "-".join(str(part) for part in path)


def build_corpus():
    with BASE_FIXTURE.open(encoding="utf-8") as fixture_file:
        base_document = json.load(fixture_file)

    rng = random.Random(SEED)
    mutations = []

    for path, _ in TARGETS:
        document = copy.deepcopy(base_document)
        parent = _resolve(document, path[:-1])
        del parent[path[-1]]
        mutations.append(
            {
                "id": f"missing-{_slug(path)}",
                "kind": "missing_field",
                "path": _pointer(path),
                "document": document,
            }
        )

    for index, (path, _) in enumerate(TARGETS):
        field = f"synthetic_{index}_{rng.getrandbits(32):08x}"
        additional_path = (*path[:-1], field)
        document = copy.deepcopy(base_document)
        parent = _resolve(document, path[:-1])
        parent[field] = {"synthetic_mutation": index}
        mutations.append(
            {
                "id": f"additional-{index:02d}",
                "kind": "additional_field",
                "path": _pointer(additional_path),
                "document": document,
            }
        )

    for path, from_type in TARGETS:
        candidates = [item for item in TYPE_REPLACEMENTS if item[0] != from_type]
        to_type, replacement = candidates[rng.randrange(len(candidates))]
        document = copy.deepcopy(base_document)
        parent = _resolve(document, path[:-1])
        parent[path[-1]] = copy.deepcopy(replacement)
        mutations.append(
            {
                "id": f"type-{_slug(path)}",
                "kind": "type_changed",
                "path": _pointer(path),
                "from_type": from_type,
                "to_type": to_type,
                "document": document,
            }
        )

    return {
        "format": "spike-08-json-mutation-corpus-v1",
        "topic": "topic-02",
        "seed": SEED,
        "base_fixture": BASE_FIXTURE.relative_to(REPOSITORY_ROOT).as_posix(),
        "mutations": mutations,
    }


def render_corpus():
    return json.dumps(build_corpus(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUTPUT_FIXTURE)
    args = parser.parse_args()
    with args.output.open("w", encoding="utf-8", newline="\n") as output_file:
        output_file.write(render_corpus())


if __name__ == "__main__":
    main()
