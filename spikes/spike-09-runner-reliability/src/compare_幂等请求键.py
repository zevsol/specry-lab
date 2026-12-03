from copy import deepcopy
import importlib
import json
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "幂等请求键-comparison.json"
idempotency_request_key = importlib.import_module("幂等请求键")


def full_request_equality(request):
    return idempotency_request_key.process_requests(request)


def logical_fingerprint(request):
    normalized = deepcopy(request)
    first_by_key = {}

    for item in normalized["requests"]:
        key = item["idempotency_key"]
        if not isinstance(key, str) or not key:
            continue
        if key in first_by_key:
            original = first_by_key[key]
            item["run_id"] = original["run_id"]
            item["attempt"] = original["attempt"]
        else:
            first_by_key[key] = item

    return idempotency_request_key.process_requests(normalized)


def compare():
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return {
        "fixture_id": fixture["fixture_id"],
        "strategies": {
            "full_request_equality": (
                "compare every request field; replay only an exact duplicate"
            ),
            "logical_fingerprint": (
                "compare every request field except run_id and attempt; "
                "replay the first response when the remaining fields match"
            ),
        },
        "cases": [
            {
                "case_id": case["case_id"],
                "input": case["input"],
                "full_request_equality": full_request_equality(case["input"]),
                "logical_fingerprint": logical_fingerprint(case["input"]),
            }
            for case in fixture["cases"]
        ],
    }


if __name__ == "__main__":
    print(json.dumps(compare(), ensure_ascii=False, indent=2, sort_keys=True))
