import json
from pathlib import Path

from 线性_pipeline import MISSING_INPUT_CODE, run_pipeline


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_FILENAMES = (
    "线性-pipeline-valid.json",
    "线性-pipeline-invalid.json",
    "线性-pipeline-boundary-empty.json",
    "线性-pipeline-boundary-unicode.json",
)


def run_pipeline_per_stage(raw: str, stages: list[dict]) -> dict:
    final_state = {"raw": raw}
    trajectory = []

    for index, stage in enumerate(stages):
        for input_index, input_key in enumerate(stage["inputs"]):
            if input_key not in final_state:
                path = f"stages[{index}].inputs[{input_index}]"
                message = (
                    f"{path} 引用了未提供的键 {input_key}；"
                    "它不等于 raw，也不是任何前序阶段的输出"
                )
                return {
                    "ok": False,
                    "error": message,
                    "diagnostics": [
                        {
                            "code": MISSING_INPUT_CODE,
                            "path": path,
                            "message": message,
                        }
                    ],
                    "final_state": final_state,
                    "connection_order": [item["name"] for item in stages],
                    "trajectory": trajectory,
                }

        inputs = {key: final_state[key] for key in stage["inputs"]}
        input_key = stage["inputs"][0]
        output_key = stage["outputs"][0]
        final_state[output_key] = inputs[input_key] + stage["operation"]["suffix"]
        outputs = {key: final_state[key] for key in stage["outputs"]}
        trajectory.append(
            {
                "index": index,
                "name": stage["name"],
                "inputs": inputs,
                "outputs": outputs,
            }
        )

    return {
        "ok": True,
        "error": "",
        "final_state": final_state,
        "connection_order": [stage["name"] for stage in stages],
        "trajectory": trajectory,
    }


def _summarize(result: dict) -> dict:
    return {
        "ok": result["ok"],
        "executed_stages": [
            step["name"] for step in result.get("trajectory", [])
        ],
        "final_state": result.get("final_state"),
        "diagnostics": [
            {"code": item["code"], "path": item["path"]}
            for item in result["diagnostics"]
        ]
        if not result["ok"]
        else [],
    }


def build_comparison() -> dict:
    cases = []
    for filename in FIXTURE_FILENAMES:
        fixture_path = SPIKE_ROOT / "fixtures" / filename
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        preflight_result = run_pipeline(fixture["raw"], fixture["stages"])
        per_stage_result = run_pipeline_per_stage(
            fixture["raw"], fixture["stages"]
        )
        cases.append(
            {
                "fixture": f"fixtures/{filename}",
                "raw": fixture["raw"],
                "preflight_all": _summarize(preflight_result),
                "check_per_stage": _summarize(per_stage_result),
            }
        )

    return {
        "strategies": ["preflight_all", "check_per_stage"],
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
