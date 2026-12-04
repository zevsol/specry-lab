import argparse
import json
from pathlib import Path
import random

SPIKE_DIR = Path(__file__).resolve().parents[1]
SOURCE_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "url-percent-escape-解码策略-valid.json"
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-05.json"
SEED = 70511
FAMILIES = {
    "posix": ("/", "/"),
    "windows": ("C:\\repo\\", "\\"),
    "unc": ("\\\\server\\share\\repo\\", "\\"),
}


def family_parts(source_case: dict, family: str) -> tuple[str, str, str, str]:
    prefix, separator = FAMILIES[family]
    protected_prefix = prefix + source_case["id"] + separator
    base_path = protected_prefix + source_case["path"].replace("/", separator)
    expected_decoded = protected_prefix + source_case["expected_decoded"].replace(
        "/", separator
    )
    return protected_prefix, separator, base_path, expected_decoded


def mutate_ascii_letter(
    base_path: str, protected_prefix: str, rng: random.Random
) -> tuple[int, str]:
    eligible_offsets = []
    index = len(protected_prefix)
    while index < len(base_path):
        character = base_path[index]
        if character == "%":
            index += 3
            continue
        if character.isascii() and character.isalpha():
            eligible_offsets.append(index)
        index += 1

    offset = rng.choice(eligible_offsets)
    replacement = f"%{ord(base_path[offset]):02X}"
    mutated = base_path[:offset] + replacement + base_path[offset + 1 :]
    return offset, mutated


def build_corpus() -> dict[str, object]:
    source_cases = json.loads(SOURCE_FIXTURE_PATH.read_text(encoding="utf-8"))["cases"]
    rng = random.Random(SEED)
    cases = []
    for family in FAMILIES:
        for source_case in source_cases:
            protected_prefix, _, base_path, expected_decoded = family_parts(
                source_case, family
            )
            offset, mutated = mutate_ascii_letter(base_path, protected_prefix, rng)
            cases.append(
                {
                    "id": f"{family}-{source_case['id']}",
                    "family": family,
                    "source_case_id": source_case["id"],
                    "operation": "percent-encode-ascii-letter",
                    "mutation_offset": offset,
                    "base_path": base_path,
                    "path": mutated,
                    "expected_decoded": expected_decoded,
                }
            )
    return {
        "schema_version": 1,
        "topic": "url-percent-escape-解码策略",
        "seed": SEED,
        "source_fixture": "fixtures/url-percent-escape-解码策略-valid.json",
        "cases": cases,
    }


def corpus_bytes() -> bytes:
    serialized = json.dumps(build_corpus(), ensure_ascii=False, indent=2) + "\n"
    return serialized.encode("utf-8")


def write_corpus(output_path: Path = FIXTURE_PATH) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(corpus_bytes())


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 topic-05 固定种子 mutation corpus。")
    parser.add_argument("--output", type=Path, default=FIXTURE_PATH)
    arguments = parser.parse_args()
    write_corpus(arguments.output)


if __name__ == "__main__":
    main()
