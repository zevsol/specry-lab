import json
import random
import unicodedata
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
BASE_FIXTURE_NAME = "重复-mapping-key-的拒绝与定位-valid.json"
BASE_FIXTURE_PATH = SPIKE_DIR / "fixtures" / BASE_FIXTURE_NAME
OUTPUT_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-01.json"
OUTPUT_NAME = "spikes/spike-06-yaml-hardening/fixtures/mutations/topic-01.json"
SEED = 60111
REPETITIONS = 3
MUTATION_KINDS = (
    "exact-duplicate",
    "empty-duplicate",
    "unicode-normalized-duplicate",
    "distinct-key-control",
)
CORPUS_SIZE = len(MUTATION_KINDS) * REPETITIONS


def build_corpus() -> dict[str, object]:
    base = json.loads(BASE_FIXTURE_PATH.read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    kinds = list(MUTATION_KINDS) * REPETITIONS
    rng.shuffle(kinds)
    mutations = []

    for index, kind in enumerate(kinds):
        case_id = f"topic-01-{index:02d}"
        source = f"<mutation-{case_id}>"
        lines = base["yaml"].splitlines()
        value = rng.choice(("alpha", "beta", "gamma"))

        if kind in ("exact-duplicate", "empty-duplicate"):
            key = rng.choice(("owner", "reviewer"))
            key_index = 1 if key == "owner" else 2
            if kind == "empty-duplicate":
                lines[key_index] = f"  {key}:"
                lines.insert(key_index + 1, f"  {key}:")
            else:
                lines.insert(key_index + 1, f"  {key}: {value}")
            expected = _duplicate_expectation(
                f"metadata.{key}", key_index + 2
            )
        elif kind == "unicode-normalized-duplicate":
            nfc = "caf\u00e9"
            nfd = unicodedata.normalize("NFD", nfc)
            first_key, second_key = (
                (nfc, nfd) if rng.choice((False, True)) else (nfd, nfc)
            )
            lines.extend(
                (
                    f"  {first_key}: first",
                    f"  {second_key}: {value}",
                )
            )
            expected = _duplicate_expectation(
                f"metadata.{second_key}", len(lines)
            )
        else:
            key = rng.choice(("approver", "auditor"))
            lines.insert(rng.randrange(1, 4), f"  {key}: {value}")
            expected = {"valid": True, "diagnostics": []}

        mutations.append(
            {
                "id": case_id,
                "mutation": kind,
                "source": source,
                "yaml": "\n".join(lines) + "\n",
                "expected": expected,
            }
        )

    return {
        "schema": "spike-06-mutation-corpus/v1",
        "topic": "duplicate-mapping-key-rejection-and-location",
        "seed": SEED,
        "base_fixture": (
            "spikes/spike-06-yaml-hardening/fixtures/" + BASE_FIXTURE_NAME
        ),
        "mutations": mutations,
    }


def _duplicate_expectation(path: str, line: int) -> dict[str, object]:
    return {
        "valid": False,
        "diagnostics": [
            {
                "code": "duplicate-mapping-key",
                "path": path,
                "line": line,
                "column": 3,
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
