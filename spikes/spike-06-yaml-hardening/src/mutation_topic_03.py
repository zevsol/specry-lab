import copy
import json
import random
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
BASE_FIXTURE_NAME = "多文档分隔符语义-valid.json"
BASE_FIXTURE_PATH = SPIKE_DIR / "fixtures" / BASE_FIXTURE_NAME
OUTPUT_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-03.json"
OUTPUT_NAME = "spikes/spike-06-yaml-hardening/fixtures/mutations/topic-03.json"
SEED = 60311
REPETITIONS = 3
MUTATION_KINDS = (
    "additional-document",
    "multiple-additional-documents",
    "block-scalar-marker-control",
    "implicit-start-control",
)
CORPUS_SIZE = len(MUTATION_KINDS) * REPETITIONS


def build_corpus() -> dict[str, object]:
    base = json.loads(BASE_FIXTURE_PATH.read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    kinds = list(MUTATION_KINDS) * REPETITIONS
    rng.shuffle(kinds)
    mutations = []

    for index, kind in enumerate(kinds):
        case_id = f"topic-03-{index:02d}"
        source = f"<mutation-{case_id}>"
        yaml_text = base["yaml"]
        document = copy.deepcopy(base["expected"]["document"])

        if kind == "additional-document":
            owner = rng.choice(("alpha", "beta", "gamma"))
            yaml_text += f"---\nmetadata:\n  owner: {owner}\n"
            expected = _multiple_document_expectation(source, ((1, 7),))
        elif kind == "multiple-additional-documents":
            first_owner = rng.choice(("alpha", "beta", "gamma"))
            second_owner = rng.choice(("first", "second", "third"))
            yaml_text += (
                f"---\nmetadata:\n  owner: {first_owner}\n"
                f"---\nmetadata:\n  owner: {second_owner}\n"
            )
            expected = _multiple_document_expectation(
                source, ((1, 7), (2, 10))
            )
        else:
            if kind == "block-scalar-marker-control":
                marker = rng.choice(("---", "..."))
                yaml_text = yaml_text.replace(
                    "    ...\n  owner:",
                    f"    ...\n    {marker}\n  owner:",
                    1,
                )
                document["metadata"]["template"] += marker + "\n"
            else:
                yaml_text = yaml_text.removeprefix("---\n")
            expected = {
                "valid": True,
                "document": document,
                "diagnostics": [],
            }

        mutations.append(
            {
                "id": case_id,
                "mutation": kind,
                "source": source,
                "yaml": yaml_text,
                "expected": expected,
            }
        )

    return {
        "schema": "spike-06-mutation-corpus/v1",
        "topic": "multi-document-separator-semantics",
        "seed": SEED,
        "base_fixture": (
            "spikes/spike-06-yaml-hardening/fixtures/" + BASE_FIXTURE_NAME
        ),
        "mutations": mutations,
    }


def _multiple_document_expectation(
    source: str, locations: tuple[tuple[int, int], ...]
) -> dict[str, object]:
    return {
        "valid": False,
        "document": None,
        "diagnostics": [
            {
                "code": "multiple-documents",
                "path": f"documents[{document_index}]",
                "message": (
                    "additional document is not allowed; "
                    "expected a single document"
                ),
                "source": source,
                "line": line,
                "column": 1,
            }
            for document_index, line in locations
        ],
    }


def render_corpus(corpus: dict[str, object]) -> str:
    return json.dumps(
        corpus, ensure_ascii=False, indent=2, sort_keys=True
    ) + "\n"


def main() -> None:
    rendered = render_corpus(build_corpus())
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8", newline="\n") as output_file:
        output_file.write(rendered)
    print(f"wrote {OUTPUT_NAME}: {CORPUS_SIZE} mutations, seed={SEED}")


if __name__ == "__main__":
    main()
