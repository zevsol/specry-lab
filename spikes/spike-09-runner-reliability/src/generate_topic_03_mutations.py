import argparse
import json
from pathlib import Path
import random


SPIKE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-03.json"
SEED = 90311
FIXTURE_ID = "topic-03-request-sequence-v1"
_OUTCOME_CHAINS = (
    ("succeeded",),
    ("cancelled",),
    ("timed_out",),
    ("timed_out", "succeeded"),
)


def generate_request_sequence(seed=SEED):
    chains = []
    for request_number, outcomes in enumerate(_OUTCOME_CHAINS, start=1):
        request_id = f"SYNTH-T03-REQUEST-{request_number:02d}"
        idempotency_key = f"synth-t03-idempotency-{request_number:02d}"
        chains.append(
            [
                {
                    "request_id": request_id,
                    "run_id": (
                        f"SYNTH-T03-RUN-{request_number:02d}-{attempt:02d}"
                    ),
                    "idempotency_key": idempotency_key,
                    "attempt": attempt,
                    "planned_outcome": outcome,
                }
                for attempt, outcome in enumerate(outcomes, start=1)
            ]
        )

    random.Random(seed).shuffle(chains)
    return {
        "fixture_id": FIXTURE_ID,
        "seed": seed,
        "requests": [request for chain in chains for request in chain],
    }


def render_fixture(fixture):
    return json.dumps(fixture, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(
        description="Generate the deterministic topic-03 synthetic request sequence."
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    args = parser.parse_args()
    fixture = generate_request_sequence()
    args.output.write_bytes(render_fixture(fixture).encode("utf-8"))


if __name__ == "__main__":
    main()
