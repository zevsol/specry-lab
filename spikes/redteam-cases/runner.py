import json

from cases import CASES
from probes import (
    detect_context_loss,
    detect_dependency_cycle,
    detect_false_green,
    detect_overdecomposition,
    detect_parallel_conflict,
    detect_silent_assumption,
    detect_spec_drift,
    detect_stale_evidence,
)


PROBES = {
    "overdecomposition": detect_overdecomposition,
    "context_loss": detect_context_loss,
    "spec_drift": detect_spec_drift,
    "dependency_cycle": detect_dependency_cycle,
    "silent_assumption": detect_silent_assumption,
    "parallel_conflict": detect_parallel_conflict,
    "stale_evidence": detect_stale_evidence,
    "false_green": detect_false_green,
}


def run_case(case):
    finding = PROBES[case["id"]](case["input"])
    if finding is None:
        finding = {
            "category": case["category"],
            "status": "no_signal",
            "evidence": [],
            "reason": "未命中该案例的最小探针规则；无信号不代表风险不存在。",
            "confidence": "not_applicable",
            "human_review_options": [
                "结合案例列出的已知盲区进行人工复核，不把无信号解释为安全证明。"
            ],
        }
    return {
        "case_id": case["id"],
        "blind_spots": list(case["blind_spots"]),
        **finding,
    }


def run_cases(cases=CASES):
    cases_by_id = {case["id"]: case for case in cases}
    return [run_case(cases_by_id[case_id]) for case_id in PROBES]


def render_json(results):
    return json.dumps(
        results,
        ensure_ascii=False,
        allow_nan=False,
        indent=2,
        sort_keys=True,
    ) + "\n"


def main():
    print(render_json(run_cases()), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
