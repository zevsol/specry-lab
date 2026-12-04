import argparse
import json
from pathlib import Path
import random

SPIKE_DIR = Path(__file__).resolve().parents[1]
SOURCE_FIXTURE_PATH = (
    SPIKE_DIR / "fixtures" / "windows-drive-与根目录语义-valid.json"
)
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-02.json"
SEED = 70211
FAMILIES = ("posix", "windows", "unc")
UNC_PREFIX = "\\\\server\\share\\repo\\"


def family_parts(source_case: dict, family: str) -> tuple[str, str, list[str]]:
    expected = source_case["expected"]
    remainder = expected["remainder"]
    remainder_segments = remainder.split("\\") if remainder else []

    if family == "windows":
        return expected["anchor"], "\\", remainder_segments
    if family == "posix":
        prefix = "/" if expected["root"] else ""
        return prefix, "/", [source_case["id"], *remainder_segments]
    return (
        UNC_PREFIX,
        "\\",
        [source_case["id"], *remainder_segments],
    )


def mutate_segments(
    segments: list[str], rng: random.Random
) -> tuple[str, list[str]]:
    operations = ["insert-current", "insert-parent"]
    normal_indexes = [
        index
        for index, segment in enumerate(segments)
        if segment not in (".", "..")
    ]
    if normal_indexes:
        operations.append("insert-parent-after-normal")

    operation = rng.choice(operations)
    mutated = list(segments)
    if operation == "insert-parent-after-normal":
        insertion_index = rng.choice(normal_indexes) + 1
        inserted_segment = ".."
    else:
        insertion_index = rng.randrange(len(mutated) + 1)
        inserted_segment = "." if operation == "insert-current" else ".."
    mutated.insert(insertion_index, inserted_segment)
    return operation, mutated


def build_corpus() -> dict[str, object]:
    source_cases = json.loads(SOURCE_FIXTURE_PATH.read_text(encoding="utf-8"))["cases"]
    rng = random.Random(SEED)
    cases = []
    for family in FAMILIES:
        for source_case in source_cases:
            prefix, separator, source_segments = family_parts(source_case, family)
            operation, mutated_segments = mutate_segments(source_segments, rng)
            cases.append(
                {
                    "id": f"{family}-{source_case['id']}",
                    "family": family,
                    "source_case_id": source_case["id"],
                    "operation": operation,
                    "base_path": prefix + separator.join(source_segments),
                    "path": prefix + separator.join(mutated_segments),
                }
            )
    return {
        "schema_version": 1,
        "topic": "windows-drive-与根目录语义",
        "seed": SEED,
        "source_fixture": "fixtures/windows-drive-与根目录语义-valid.json",
        "cases": cases,
    }


def corpus_bytes() -> bytes:
    serialized = json.dumps(build_corpus(), ensure_ascii=False, indent=2) + "\n"
    return serialized.encode("utf-8")


def write_corpus(output_path: Path = FIXTURE_PATH) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(corpus_bytes())


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 topic-02 固定种子 mutation corpus。")
    parser.add_argument("--output", type=Path, default=FIXTURE_PATH)
    arguments = parser.parse_args()
    write_corpus(arguments.output)


if __name__ == "__main__":
    main()
