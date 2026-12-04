import argparse
import copy
import json
from pathlib import Path
import random

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_DIR.parents[1]
BASE_FIXTURE = (
    SPIKE_DIR / "fixtures" / "root-object-与-additional-properties-valid.json"
)
OUTPUT_FIXTURE = SPIKE_DIR / "fixtures" / "mutations" / "topic-01.json"
SEED = 80111
ROOT_FIELDS = ("ideas", "architecture", "flows", "tasks")
TYPE_REPLACEMENTS = (
    ("null", None),
    ("boolean", False),
    ("number", 17),
    ("string", "not-an-array"),
    ("object", {"synthetic": "not-an-array"}),
)


def build_corpus():
    with BASE_FIXTURE.open(encoding="utf-8") as fixture_file:
        base_document = json.load(fixture_file)

    rng = random.Random(SEED)
    mutations = []

    for field in ROOT_FIELDS:
        document = copy.deepcopy(base_document)
        del document[field]
        mutations.append(
            {
                "id": f"missing-{field}",
                "kind": "missing_field",
                "path": f"/{field}",
                "document": document,
            }
        )

    for index in range(len(ROOT_FIELDS)):
        field = f"synthetic_{index}_{rng.getrandbits(32):08x}"
        document = copy.deepcopy(base_document)
        document[field] = {"synthetic_mutation": index}
        mutations.append(
            {
                "id": f"additional-{index:02d}",
                "kind": "additional_field",
                "path": f"/{field}",
                "document": document,
            }
        )

    for field in ROOT_FIELDS:
        replacement_type, replacement = TYPE_REPLACEMENTS[
            rng.randrange(len(TYPE_REPLACEMENTS))
        ]
        document = copy.deepcopy(base_document)
        document[field] = copy.deepcopy(replacement)
        mutations.append(
            {
                "id": f"type-{field}",
                "kind": "type_changed",
                "path": f"/{field}",
                "from_type": "array",
                "to_type": replacement_type,
                "document": document,
            }
        )

    return {
        "format": "spike-08-json-mutation-corpus-v1",
        "topic": "topic-01",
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
