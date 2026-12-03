import random


MISSING_INPUT_CODE = "LINEAR_PIPELINE_MISSING_INPUT"


def generate_random_linear_graph(seed: int, node_count: int) -> dict:
    if node_count < 1:
        raise ValueError("node_count 必须大于等于 1")

    rng = random.Random(seed)
    node_names = [f"node_{index:03d}" for index in range(node_count)]
    rng.shuffle(node_names)

    nodes = []
    edges = []
    previous_output = None

    for position, name in enumerate(node_names):
        input_key = "raw" if previous_output is None else previous_output
        output_key = f"value_{position:03d}"
        node = {
            "name": name,
            "inputs": [input_key],
            "outputs": [output_key],
            "operation": {
                "type": "append",
                "suffix": f"::{rng.getrandbits(32):08x}",
            },
        }
        if nodes:
            edges.append(
                {
                    "source": nodes[-1]["name"],
                    "target": name,
                    "key": previous_output,
                }
            )
        nodes.append(node)
        previous_output = output_key

    return {
        "seed": seed,
        "raw": f"raw-{rng.getrandbits(32):08x}",
        "nodes": nodes,
        "edges": edges,
    }


def _diagnose_missing_inputs(stages: list[dict]) -> list[dict]:
    available_keys = {"raw"}
    located_diagnostics = []

    for stage_index, stage in enumerate(stages):
        for input_index, input_key in enumerate(stage["inputs"]):
            if input_key not in available_keys:
                path = f"stages[{stage_index}].inputs[{input_index}]"
                message = (
                    f"{path} 引用了未提供的键 {input_key}；"
                    "它不等于 raw，也不是任何前序阶段的输出"
                )
                located_diagnostics.append(
                    (
                        stage_index,
                        input_index,
                        {
                            "code": MISSING_INPUT_CODE,
                            "path": path,
                            "message": message,
                        },
                    )
                )
        available_keys.update(stage["outputs"])

    located_diagnostics.sort(
        key=lambda item: (item[0], item[1], item[2]["code"])
    )
    return [diagnostic for _, _, diagnostic in located_diagnostics]


def run_pipeline(raw: str, stages: list[dict]) -> dict:
    diagnostics = _diagnose_missing_inputs(stages)
    if diagnostics:
        return {
            "ok": False,
            "error": diagnostics[0]["message"],
            "diagnostics": diagnostics,
        }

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
