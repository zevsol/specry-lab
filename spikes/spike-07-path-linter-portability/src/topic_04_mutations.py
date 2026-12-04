import argparse
import json
from pathlib import Path
import random

SPIKE_DIR = Path(__file__).resolve().parents[1]
SOURCE_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "混合斜杠规范化-valid.json"
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-04.json"
SEED = 70411
FAMILIES = {
    "posix": ("/", "/"),
    "windows": ("C:\\repo\\", "\\"),
    "unc": ("\\\\server\\share\\repo\\", "\\"),
}


def source_tail(source_case: dict) -> str:
    normalized = source_case["expected_normalized"]
    if normalized.startswith("//"):
        remainder = "/".join(normalized[2:].split("/")[2:])
    elif normalized[1:3] == ":/":
        remainder = normalized[3:]
    else:
        remainder = normalized
    return f"{source_case['id']}/{remainder}"


def family_parts(source_case: dict, family: str) -> tuple[str, str, str]:
    prefix, separator = FAMILIES[family]
    tail = source_tail(source_case).replace("/", separator)
    return prefix, separator, tail


def mutate_separator(
    base_path: str, prefix: str, separator: str, rng: random.Random
) -> tuple[str, int, str]:
    eligible_offsets = [
        offset
        for offset in range(len(prefix), len(base_path))
        if base_path[offset] == separator
    ]
    offset = rng.choice(eligible_offsets)
    replacement = "\\" if separator == "/" else "/"
    operation = (
        "forward-to-backslash" if separator == "/" else "backslash-to-forward"
    )
    mutated = base_path[:offset] + replacement + base_path[offset + 1 :]
    return operation, offset, mutated


def build_corpus() -> dict[str, object]:
    source_cases = json.loads(SOURCE_FIXTURE_PATH.read_text(encoding="utf-8"))["cases"]
    rng = random.Random(SEED)
    cases = []
    for family in FAMILIES:
        for source_case in source_cases:
            prefix, separator, tail = family_parts(source_case, family)
            base_path = prefix + tail
            operation, offset, mutated = mutate_separator(
                base_path, prefix, separator, rng
            )
            cases.append(
                {
                    "id": f"{family}-{source_case['id']}",
                    "family": family,
                    "source_case_id": source_case["id"],
                    "operation": operation,
                    "mutation_offset": offset,
                    "base_path": base_path,
                    "path": mutated,
                    "expected_normalized": base_path.replace("\\", "/"),
                }
            )
    return {
        "schema_version": 1,
        "topic": "混合斜杠规范化",
        "seed": SEED,
        "source_fixture": "fixtures/混合斜杠规范化-valid.json",
        "cases": cases,
    }


def corpus_bytes() -> bytes:
    serialized = json.dumps(build_corpus(), ensure_ascii=False, indent=2) + "\n"
    return serialized.encode("utf-8")


def write_corpus(output_path: Path = FIXTURE_PATH) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(corpus_bytes())


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 topic-04 固定种子 mutation corpus。")
    parser.add_argument("--output", type=Path, default=FIXTURE_PATH)
    arguments = parser.parse_args()
    write_corpus(arguments.output)


if __name__ == "__main__":
    main()
