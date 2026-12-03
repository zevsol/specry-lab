def run_pipeline(raw: str, stages: list[dict]) -> dict:
    final_state = {"raw": raw}
    trajectory = []

    for index, stage in enumerate(stages):
        inputs = {key: final_state.get(key) for key in stage["inputs"]}
        input_key = stage["inputs"][0]
        output_key = stage["outputs"][0]
        final_state[output_key] = inputs[input_key] + stage["operation"]["suffix"]
        outputs = {key: final_state.get(key) for key in stage["outputs"]}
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
