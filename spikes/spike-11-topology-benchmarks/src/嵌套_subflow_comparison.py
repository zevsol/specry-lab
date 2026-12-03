import json
from pathlib import Path

from 嵌套_subflow import MISSING_NODE_CODE, _run_flow, run_nested_subflow


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_FILENAMES = (
    "嵌套-subflow-valid.json",
    "嵌套-subflow-invalid.json",
    "嵌套-subflow-boundary-empty.json",
    "嵌套-subflow-boundary-unicode.json",
)


def _diagnose_subflow_tree(node: dict, node_path: str) -> list[dict]:
    subflow = node["subflow"]
    subflow_path = f"{node_path}.subflow"
    declared_names = {inner["name"] for inner in subflow["nodes"]}
    diagnostics = []

    for reference in ("entry", "output"):
        name = subflow[reference]
        if name not in declared_names:
            path = f"{subflow_path}.{reference}"
            diagnostics.append(
                {
                    "code": MISSING_NODE_CODE,
                    "path": path,
                    "message": (
                        f"{path} 引用了未声明的内部节点 {name}；"
                        f"subflow.{reference} 必须引用 subflow.nodes 中已声明的节点"
                    ),
                }
            )

    for inner_index, inner in enumerate(subflow["nodes"]):
        if "subflow" in inner:
            diagnostics.extend(
                _diagnose_subflow_tree(
                    inner,
                    f"{subflow_path}.nodes[{inner_index}]",
                )
            )

    return diagnostics


def _failure(diagnostics: list[dict], trajectory: list[dict], final_values: dict) -> dict:
    return {
        "ok": False,
        "error": diagnostics[0]["message"],
        "diagnostics": diagnostics,
        "completion_sequence": [step["name"] for step in trajectory],
        "trajectory": trajectory,
        "final_values": final_values,
    }


def run_nested_subflow_at_subflow(graph: dict) -> dict:
    nodes = graph["nodes"]
    nodes_by_name = {node["name"]: node for node in nodes}
    node_indexes = {node["name"]: index for index, node in enumerate(nodes)}
    successors = {node["name"]: [] for node in nodes}
    predecessors = {node["name"]: [] for node in nodes}
    remaining_predecessors = {node["name"]: 0 for node in nodes}

    for edge in graph["edges"]:
        source = edge["source"]
        target = edge["target"]
        successors[source].append(target)
        predecessors[target].append(source)
        remaining_predecessors[target] += 1

    ready = [
        node["name"]
        for node in nodes
        if remaining_predecessors[node["name"]] == 0
    ]
    final_values = {}
    trajectory = []

    while ready:
        name = ready.pop(0)
        node = nodes_by_name[name]

        if "subflow" in node:
            diagnostics = _diagnose_subflow_tree(
                node,
                f"nodes[{node_indexes[name]}]",
            )
            if diagnostics:
                return _failure(diagnostics, trajectory, final_values)

        inputs = {
            predecessor: final_values[predecessor]
            for predecessor in predecessors[name]
        }
        step = {
            "index": len(trajectory),
            "name": name,
            "inputs": inputs,
        }

        if "subflow" in node:
            subflow = node["subflow"]
            nested_result = _run_flow(
                subflow,
                entry_name=subflow["entry"],
                entry_value=sum(inputs.values()),
            )
            output = nested_result["final_values"][subflow["output"]]
            step["subflow"] = nested_result
        elif "value" in node:
            output = node["value"]
        else:
            output = sum(inputs.values())

        final_values[name] = output
        step["output"] = output
        trajectory.append(step)

        for target in successors[name]:
            remaining_predecessors[target] -= 1
            if remaining_predecessors[target] == 0:
                ready.append(target)

    return {
        "completion_sequence": [step["name"] for step in trajectory],
        "trajectory": trajectory,
        "final_values": final_values,
    }


def _summarize(result: dict) -> dict:
    ok = result.get("ok", True)
    return {
        "ok": ok,
        "executed_nodes": result.get("completion_sequence", []),
        "subflows": {
            step["name"]: _summarize(step["subflow"])
            for step in result.get("trajectory", [])
            if "subflow" in step
        },
        "final_values": result.get("final_values"),
        "diagnostics": [
            {"code": item["code"], "path": item["path"]}
            for item in result["diagnostics"]
        ]
        if not ok
        else [],
    }


def build_comparison() -> dict:
    cases = []
    for filename in FIXTURE_FILENAMES:
        fixture_path = SPIKE_ROOT / "fixtures" / filename
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}
        preflight_result = run_nested_subflow(graph)
        at_subflow_result = run_nested_subflow_at_subflow(graph)
        cases.append(
            {
                "fixture": f"fixtures/{filename}",
                "input": graph,
                "preflight_all": _summarize(preflight_result),
                "validate_at_subflow": _summarize(at_subflow_result),
            }
        )

    return {
        "strategies": ["preflight_all", "validate_at_subflow"],
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
