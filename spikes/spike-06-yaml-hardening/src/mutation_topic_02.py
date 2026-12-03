import copy
import json
import random
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
BASE_FIXTURE_NAME = "alias-深度与展开上限-valid.json"
BASE_FIXTURE_PATH = SPIKE_DIR / "fixtures" / BASE_FIXTURE_NAME
OUTPUT_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-02.json"
OUTPUT_NAME = "spikes/spike-06-yaml-hardening/fixtures/mutations/topic-02.json"
SEED = 60211
REPETITIONS = 3
MUTATION_KINDS = (
    "depth-over-limit",
    "expansion-over-limit",
    "at-limit-control",
    "plain-scalar-control",
)
CORPUS_SIZE = len(MUTATION_KINDS) * REPETITIONS


def build_corpus() -> dict[str, object]:
    base = json.loads(BASE_FIXTURE_PATH.read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    kinds = list(MUTATION_KINDS) * REPETITIONS
    rng.shuffle(kinds)
    mutations = []

    for index, kind in enumerate(kinds):
        case_id = f"topic-02-{index:02d}"
        source = f"<mutation-{case_id}>"
        yaml_text = base["yaml"]
        limits = dict(base["limits"])
        document = copy.deepcopy(base["expected"]["document"])

        if kind == "depth-over-limit":
            limits["max_alias_depth"] = 2
            limits["max_alias_expansions"] = rng.choice((6, 7, 8))
            expected = _limit_expectation(
                source,
                "alias-depth-exceeded",
                "alias depth 3 exceeds limit 2",
            )
        elif kind == "expansion-over-limit":
            limit = rng.choice((3, 4, 5))
            limits["max_alias_expansions"] = limit
            expected = _limit_expectation(
                source,
                "alias-expansion-exceeded",
                f"alias expansion 6 exceeds limit {limit}",
            )
        else:
            if kind == "plain-scalar-control":
                key = rng.choice(("owner", "reviewer", "approver"))
                value = rng.choice(("alpha", "beta", "gamma"))
                yaml_text += f"{key}: {value}\n"
                document[key] = value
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
                "limits": limits,
                "expected": expected,
            }
        )

    return {
        "schema": "spike-06-mutation-corpus/v1",
        "topic": "alias-depth-and-expansion-limits",
        "seed": SEED,
        "base_fixture": (
            "spikes/spike-06-yaml-hardening/fixtures/" + BASE_FIXTURE_NAME
        ),
        "mutations": mutations,
    }


def _limit_expectation(
    source: str, code: str, message: str
) -> dict[str, object]:
    return {
        "valid": False,
        "document": None,
        "diagnostics": [
            {
                "code": code,
                "path": "root",
                "message": message,
                "source": source,
                "line": 6,
                "column": 7,
            }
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
