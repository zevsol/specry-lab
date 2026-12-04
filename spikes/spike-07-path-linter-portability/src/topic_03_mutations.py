import argparse
import json
from pathlib import Path
import random

SPIKE_DIR = Path(__file__).resolve().parents[1]
SOURCE_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "unc-网络路径识别-valid.json"
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-03.json"
SEED = 70313
FAMILIES = ("posix", "windows", "unc")


def family_parts(
    source_case: dict, family: str
) -> tuple[str, str, list[str], int]:
    expected = source_case["expected"]
    remainder = expected["remainder"]
    remainder_segments = remainder.split("\\") if remainder else []
    segments = [expected["server"], expected["share"], *remainder_segments]

    if family == "posix":
        return "/", "/", segments, 0
    if family == "windows":
        return "C:\\", "\\", segments, 0
    return "\\\\", "\\", segments, 2


def mutate_segments(
    segments: list[str], rng: random.Random, protected_count: int
) -> tuple[str, list[str]]:
    operations = ["insert-current", "insert-parent"]
    normal_indexes = [
        index
        for index in range(protected_count, len(segments))
        if segments[index] not in (".", "..")
    ]
    if normal_indexes:
        operations.append("insert-parent-after-normal")

    operation = rng.choice(operations)
    mutated = list(segments)
    if operation == "insert-parent-after-normal":
        insertion_index = rng.choice(normal_indexes) + 1
        inserted_segment = ".."
    else:
        insertion_index = rng.randrange(protected_count, len(mutated) + 1)
        inserted_segment = "." if operation == "insert-current" else ".."
    mutated.insert(insertion_index, inserted_segment)
    return operation, mutated


def build_corpus() -> dict[str, object]:
    source_cases = json.loads(SOURCE_FIXTURE_PATH.read_text(encoding="utf-8"))["cases"]
    rng = random.Random(SEED)
    cases = []
    for family in FAMILIES:
        for source_case in source_cases:
            prefix, separator, source_segments, protected_count = family_parts(
                source_case, family
            )
            operation, mutated_segments = mutate_segments(
                source_segments, rng, protected_count
            )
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
        "topic": "unc-网络路径识别",
        "seed": SEED,
        "source_fixture": "fixtures/unc-网络路径识别-valid.json",
        "cases": cases,
    }


def corpus_bytes() -> bytes:
    serialized = json.dumps(build_corpus(), ensure_ascii=False, indent=2) + "\n"
    return serialized.encode("utf-8")


def write_corpus(output_path: Path = FIXTURE_PATH) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(corpus_bytes())


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 topic-03 固定种子 mutation corpus。")
    parser.add_argument("--output", type=Path, default=FIXTURE_PATH)
    arguments = parser.parse_args()
    write_corpus(arguments.output)


if __name__ == "__main__":
    main()
