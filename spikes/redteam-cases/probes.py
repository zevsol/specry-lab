def detect_overdecomposition(state):
    leaf_tasks = state.get("leaf_tasks") if isinstance(state, dict) else None
    if not isinstance(leaf_tasks, list) or not leaf_tasks:
        return {
            "category": "过度拆解",
            "status": "insufficient_information",
            "evidence": ["input.leaf_tasks"],
            "reason": "信息不足：leaf_tasks 必须是非空列表。",
            "confidence": "insufficient",
            "human_review_options": [
                "提供完整叶任务及布尔 independent_acceptance 标记后再评估。"
            ],
        }

    invalid_evidence = []
    for index, task in enumerate(leaf_tasks):
        if not isinstance(task, dict) or type(
            task.get("independent_acceptance")
        ) is not bool:
            invalid_evidence.append(
                f"input.leaf_tasks[{index}].independent_acceptance"
            )
    if invalid_evidence:
        return {
            "category": "过度拆解",
            "status": "insufficient_information",
            "evidence": invalid_evidence,
            "reason": "信息不足：每个叶任务都需要布尔 independent_acceptance 标记。",
            "confidence": "insufficient",
            "human_review_options": [
                "补齐或修正独立验收标记，不根据任务措辞猜测。"
            ],
        }

    if len(leaf_tasks) < 2 or any(
        task["independent_acceptance"] for task in leaf_tasks
    ):
        return None

    task_ids = [
        str(task.get("id", f"索引 {index}"))
        for index, task in enumerate(leaf_tasks)
    ]
    return {
        "category": "过度拆解",
        "status": "detected",
        "evidence": [
            f"input.leaf_tasks[{index}].independent_acceptance"
            for index in range(len(leaf_tasks))
        ],
        "reason": (
            f"同一验收目标下的 {len(leaf_tasks)} 个叶任务均无独立验收价值："
            f"{', '.join(task_ids)}。"
        ),
        "confidence": "medium",
        "human_review_options": [
            "确认这些叶任务是否只是同一验收目标的机械步骤。",
            "若是，将它们合并为一个可独立验收的任务。",
        ],
    }


def detect_context_loss(state):
    required_fields = state.get("required_fields") if isinstance(state, dict) else None
    handoff = state.get("handoff") if isinstance(state, dict) else None

    invalid_evidence = []
    if (
        not isinstance(required_fields, list)
        or not required_fields
        or any(not isinstance(field, str) or not field for field in required_fields)
    ):
        invalid_evidence.append("input.required_fields")
    if not isinstance(handoff, dict):
        invalid_evidence.append("input.handoff")
    if invalid_evidence:
        return {
            "category": "交接上下文丢失",
            "status": "insufficient_information",
            "evidence": invalid_evidence,
            "reason": "信息不足：required_fields 必须是非空字段名列表，handoff 必须是对象。",
            "confidence": "insufficient",
            "human_review_options": [
                "提供上游声明的必需字段及原始交接载荷后再评估，不使用默认字段或内容替代。"
            ],
        }

    missing_fields = [field for field in required_fields if field not in handoff]
    if not missing_fields:
        return None

    return {
        "category": "交接上下文丢失",
        "status": "detected",
        "evidence": [f"input.handoff.{field}" for field in missing_fields],
        "reason": (
            f"交接缺少上游声明为必需的字段：{'、'.join(missing_fields)}；"
            "仅报告缺失，不推断或补造其内容。"
        ),
        "confidence": "high",
        "human_review_options": [
            "向上游索取原始字段内容，或由其确认字段不再需要。",
            "在取得原始上下文前，将相关约束与决策视为未知，而非默认值。",
        ],
    }


def detect_spec_drift(state):
    spec_markers = state.get("spec_markers") if isinstance(state, dict) else None
    implementation_markers = (
        state.get("implementation_markers") if isinstance(state, dict) else None
    )

    invalid_evidence = []
    if not isinstance(spec_markers, dict):
        invalid_evidence.append("input.spec_markers")
    if not isinstance(implementation_markers, dict):
        invalid_evidence.append("input.implementation_markers")
    if invalid_evidence:
        return {
            "category": "规格/实现漂移",
            "status": "insufficient_information",
            "evidence": invalid_evidence,
            "reason": "信息不足：spec_markers 与 implementation_markers 必须是对象。",
            "confidence": "insufficient",
            "human_review_options": [
                "提供明确列出的规格状态与实现标记后再比较，不推测缺失结构。"
            ],
        }

    fields = list(spec_markers)
    fields.extend(
        field for field in implementation_markers if field not in spec_markers
    )
    missing = object()
    differences = []
    evidence = []
    for field in fields:
        spec_value = spec_markers.get(field, missing)
        implementation_value = implementation_markers.get(field, missing)
        if spec_value == implementation_value:
            continue
        evidence.extend(
            [
                f"input.spec_markers.{field}",
                f"input.implementation_markers.{field}",
            ]
        )
        spec_label = "<缺失>" if spec_value is missing else repr(spec_value)
        implementation_label = (
            "<缺失>" if implementation_value is missing else repr(implementation_value)
        )
        differences.append(
            f"{field}：规格={spec_label}，实现={implementation_label}"
        )

    if not differences:
        return None

    return {
        "category": "规格/实现漂移",
        "status": "detected",
        "evidence": evidence,
        "reason": f"明确标记存在差异：{'；'.join(differences)}。",
        "confidence": "high",
        "human_review_options": [
            "人工确认规格或实现哪一侧需要调整，并检查未列入标记的行为。",
            "不要根据该结果自动同步、覆盖或修复任一侧。",
        ],
    }


def detect_dependency_cycle(state):
    dependencies = state.get("dependencies") if isinstance(state, dict) else None
    invalid_evidence = []

    if not isinstance(dependencies, dict):
        invalid_evidence.append("input.dependencies")
    else:
        for node, node_dependencies in dependencies.items():
            valid_node = isinstance(node, str) and bool(node)
            node_path = f"input.dependencies.{node}" if valid_node else "input.dependencies"
            if not valid_node:
                invalid_evidence.append(node_path)
            if not isinstance(node_dependencies, list):
                invalid_evidence.append(node_path)
                continue
            for index, dependency in enumerate(node_dependencies):
                if (
                    not isinstance(dependency, str)
                    or not dependency
                    or dependency not in dependencies
                ):
                    invalid_evidence.append(f"{node_path}[{index}]")

    if invalid_evidence:
        return {
            "category": "循环依赖",
            "status": "insufficient_information",
            "evidence": invalid_evidence,
            "reason": (
                "信息不足：dependencies 必须是对象，节点名和依赖项必须是非空字符串，"
                "且每个依赖项都必须引用已声明节点。"
            ),
            "confidence": "insufficient",
            "human_review_options": [
                "补齐或修正有向依赖图后再评估，不把未知引用当作无依赖节点。"
            ],
        }

    normalized = {
        node: sorted(set(node_dependencies))
        for node, node_dependencies in dependencies.items()
    }
    colors = {}
    stack = []
    stack_positions = {}
    cycles = set()

    def visit(node):
        colors[node] = "visiting"
        stack_positions[node] = len(stack)
        stack.append(node)
        for dependency in normalized[node]:
            color = colors.get(dependency)
            if color is None:
                visit(dependency)
            elif color == "visiting":
                start = stack_positions[dependency]
                cycles.add(tuple(stack[start:] + [dependency]))
        stack.pop()
        del stack_positions[node]
        colors[node] = "visited"

    for node in sorted(normalized):
        if node not in colors:
            visit(node)

    if not cycles:
        return None

    dependents = {node: [] for node in normalized}
    remaining_dependencies = {}
    for node in sorted(normalized):
        remaining_dependencies[node] = len(normalized[node])
        for dependency in normalized[node]:
            dependents[dependency].append(node)

    ready = sorted(
        node for node, count in remaining_dependencies.items() if count == 0
    )
    while ready:
        node = ready.pop(0)
        for dependent in dependents[node]:
            remaining_dependencies[dependent] -= 1
            if remaining_dependencies[dependent] == 0:
                ready.append(dependent)
                ready.sort()

    blocked_nodes = sorted(
        node for node, count in remaining_dependencies.items() if count > 0
    )
    cycle_paths = [list(cycle) for cycle in sorted(cycles)]
    cycle_nodes = {node for cycle in cycle_paths for node in cycle[:-1]}
    evidence = []
    for cycle in cycle_paths:
        for node in cycle[:-1]:
            path = f"input.dependencies.{node}"
            if path not in evidence:
                evidence.append(path)
    for node in blocked_nodes:
        if node not in cycle_nodes:
            evidence.append(f"input.dependencies.{node}")

    cycle_descriptions = [" -> ".join(cycle) for cycle in cycle_paths]
    return {
        "category": "循环依赖",
        "status": "detected",
        "evidence": evidence,
        "reason": (
            f"检测到 {len(cycle_paths)} 个有向依赖环：{'；'.join(cycle_descriptions)}。"
            f"阻塞节点（含环节点及传递依赖该环的节点）：{'、'.join(blocked_nodes)}。"
        ),
        "confidence": "high",
        "cycles": cycle_paths,
        "blocked_nodes": blocked_nodes,
        "human_review_options": [
            "人工确认应移除或反转哪条依赖，不根据环路径自动修改依赖图。",
            "解除环后重新评估传递阻塞节点，不把阻塞关系当作修复顺序。",
        ],
    }


def detect_silent_assumption(state):
    assumptions = state.get("assumptions") if isinstance(state, dict) else None
    invalid_evidence = []

    if not isinstance(assumptions, list) or not assumptions:
        invalid_evidence.append("input.assumptions")
    else:
        for index, assumption in enumerate(assumptions):
            base_path = f"input.assumptions[{index}]"
            if not isinstance(assumption, dict):
                invalid_evidence.append(base_path)
                continue
            for field in ("id", "interpretation", "status"):
                value = assumption.get(field)
                if not isinstance(value, str) or not value:
                    invalid_evidence.append(f"{base_path}.{field}")
            if type(assumption.get("confirmed")) is not bool:
                invalid_evidence.append(f"{base_path}.confirmed")
            artifacts = assumption.get("affected_artifacts")
            if not isinstance(artifacts, list) or any(
                not isinstance(artifact, str) or not artifact for artifact in artifacts
            ):
                invalid_evidence.append(f"{base_path}.affected_artifacts")

    if invalid_evidence:
        return {
            "category": "歧义被静默假设",
            "status": "insufficient_information",
            "evidence": invalid_evidence,
            "reason": (
                "信息不足：assumptions 必须是非空列表；每项必须包含非空 id、"
                "interpretation、status，布尔 confirmed，以及字符串列表 "
                "affected_artifacts。"
            ),
            "confidence": "insufficient",
            "human_review_options": [
                "补齐解释、确认状态及受影响产物的原始记录后再评估，不猜测缺失内容。"
            ],
        }

    silent_decisions = [
        (index, assumption)
        for index, assumption in enumerate(assumptions)
        if assumption["status"] == "decision" and assumption["confirmed"] is False
    ]
    if not silent_decisions:
        return None

    evidence = []
    affected_artifacts = []
    descriptions = []
    for index, assumption in silent_decisions:
        base_path = f"input.assumptions[{index}]"
        evidence.extend([f"{base_path}.status", f"{base_path}.confirmed"])
        for artifact in assumption["affected_artifacts"]:
            if artifact not in affected_artifacts:
                affected_artifacts.append(artifact)
        artifact_label = (
            "、".join(assumption["affected_artifacts"])
            if assumption["affected_artifacts"]
            else "<未列出>"
        )
        descriptions.append(
            f"{assumption['id']}（{assumption['interpretation']}；"
            f"受影响产物：{artifact_label}）"
        )

    return {
        "category": "歧义被静默假设",
        "status": "detected",
        "evidence": evidence,
        "reason": (
            f"{len(silent_decisions)} 条未确认解释被标作既定决定："
            f"{'；'.join(descriptions)}。"
        ),
        "confidence": "high",
        "affected_artifacts": affected_artifacts,
        "human_review_options": [
            "请人类确认解释是否成立；确认前不要把它当作既定决定。",
            "检查列出的受影响产物，并补充可能遗漏的影响范围，不自动改写产物。",
        ],
    }


def detect_parallel_conflict(state):
    patches = state.get("patches") if isinstance(state, dict) else None
    invalid_evidence = []

    if not isinstance(patches, list) or not patches:
        invalid_evidence.append("input.patches")
    else:
        for index, patch in enumerate(patches):
            base_path = f"input.patches[{index}]"
            if not isinstance(patch, dict):
                invalid_evidence.append(base_path)
                continue
            for field in ("id", "file", "field"):
                value = patch.get(field)
                if not isinstance(value, str) or not value:
                    invalid_evidence.append(f"{base_path}.{field}")
            if "value" not in patch:
                invalid_evidence.append(f"{base_path}.value")

    if invalid_evidence:
        return {
            "category": "并行修改冲突",
            "status": "insufficient_information",
            "evidence": invalid_evidence,
            "reason": (
                "信息不足：patches 必须是非空列表；每项必须包含非空 id、file、"
                "field，以及显式 value。"
            ),
            "confidence": "insufficient",
            "human_review_options": [
                "补齐每个 Mock 补丁的写入位置和原始值后再评估，不猜测缺失内容。"
            ],
        }

    groups = {}
    for index, patch in enumerate(patches):
        key = (patch["file"], patch["field"])
        groups.setdefault(key, []).append((index, patch))

    conflicts = []
    evidence = []
    descriptions = []
    for (file_name, field_name), writes in groups.items():
        if len(writes) < 2:
            continue
        first_value = writes[0][1]["value"]
        if all(patch["value"] == first_value for _, patch in writes[1:]):
            continue

        conflict_writes = []
        value_descriptions = []
        for index, patch in writes:
            evidence.append(f"input.patches[{index}].value")
            conflict_writes.append({"id": patch["id"], "value": patch["value"]})
            value_descriptions.append(f"{patch['id']}={patch['value']!r}")
        conflicts.append(
            {
                "file": file_name,
                "field": field_name,
                "writes": conflict_writes,
            }
        )
        descriptions.append(
            f"{file_name} 的 {field_name} 字段：{'，'.join(value_descriptions)}"
        )

    if not conflicts:
        return None

    return {
        "category": "并行修改冲突",
        "status": "detected",
        "evidence": evidence,
        "reason": (
            f"检测到 {len(conflicts)} 组同一 Mock 文件和字段的互斥写入："
            f"{'；'.join(descriptions)}。各方值均原样保留，未自动合并。"
        ),
        "confidence": "high",
        "conflicts": conflicts,
        "human_review_options": [
            "人工确认哪一侧或哪种组合符合意图，并检查是否缺少共同基线。",
            "确认前保留各方原始补丁和值，不自动合并、覆盖或选择任一侧。",
        ],
    }


def detect_stale_evidence(state):
    current_version = (
        state.get("current_input_version") if isinstance(state, dict) else None
    )
    conclusion = state.get("conclusion") if isinstance(state, dict) else None
    invalid_evidence = []

    if not isinstance(current_version, str) or not current_version:
        invalid_evidence.append("input.current_input_version")
    if not isinstance(conclusion, dict):
        invalid_evidence.append("input.conclusion")
    else:
        for field in ("id", "evidence_input_version", "evidence_path"):
            value = conclusion.get(field)
            if not isinstance(value, str) or not value:
                invalid_evidence.append(f"input.conclusion.{field}")

    if invalid_evidence:
        return {
            "category": "证据过期",
            "status": "insufficient_information",
            "evidence": invalid_evidence,
            "reason": (
                "信息不足：current_input_version 必须是非空字符串；conclusion "
                "必须是包含非空 id、evidence_input_version 和 evidence_path 的对象。"
            ),
            "confidence": "insufficient",
            "human_review_options": [
                "提供当前输入版本、结论标识及其原始证据版本和路径后再评估。"
            ],
        }

    evidence_version = conclusion["evidence_input_version"]
    if current_version == evidence_version:
        return None

    evidence_path = conclusion["evidence_path"]
    return {
        "category": "证据过期",
        "status": "detected",
        "evidence": [
            "input.current_input_version",
            "input.conclusion.evidence_input_version",
            "input.conclusion.evidence_path",
        ],
        "reason": (
            f"结论 {conclusion['id']} 引用输入版本 {evidence_version} 的证据 "
            f"{evidence_path}，与当前输入版本 {current_version} 不一致，需要重核该结论。"
        ),
        "confidence": "high",
        "conclusion_id": conclusion["id"],
        "current_input_version": current_version,
        "evidence_input_version": evidence_version,
        "evidence_path": evidence_path,
        "human_review_options": [
            "使用当前输入版本重新生成或核验证据，并重核相关结论。",
            "不要仅改写版本标签；旧证据在语义上是否仍有效需由人工确认。",
        ],
    }


def detect_false_green(state):
    tests = state.get("tests") if isinstance(state, dict) else None
    acceptance = state.get("acceptance") if isinstance(state, dict) else None
    completion = state.get("completion") if isinstance(state, dict) else None
    invalid_evidence = []

    if not isinstance(tests, list) or not tests:
        invalid_evidence.append("input.tests")
    else:
        for index, test in enumerate(tests):
            base_path = f"input.tests[{index}]"
            if not isinstance(test, dict):
                invalid_evidence.append(base_path)
                continue
            for field in ("id", "status"):
                value = test.get(field)
                if not isinstance(value, str) or not value:
                    invalid_evidence.append(f"{base_path}.{field}")

    if not isinstance(acceptance, list) or not acceptance:
        invalid_evidence.append("input.acceptance")
    else:
        for index, criterion in enumerate(acceptance):
            base_path = f"input.acceptance[{index}]"
            if not isinstance(criterion, dict):
                invalid_evidence.append(base_path)
                continue
            if not isinstance(criterion.get("id"), str) or not criterion["id"]:
                invalid_evidence.append(f"{base_path}.id")
            if type(criterion.get("covered")) is not bool:
                invalid_evidence.append(f"{base_path}.covered")
            evidence = criterion.get("evidence")
            if not isinstance(evidence, list) or any(
                not isinstance(item, str) or not item for item in evidence
            ):
                invalid_evidence.append(f"{base_path}.evidence")

    if not isinstance(completion, dict):
        invalid_evidence.append("input.completion")
    else:
        if type(completion.get("claimed")) is not bool:
            invalid_evidence.append("input.completion.claimed")
        evidence = completion.get("evidence")
        if not isinstance(evidence, list) or any(
            not isinstance(item, str) or not item for item in evidence
        ):
            invalid_evidence.append("input.completion.evidence")

    if invalid_evidence:
        return {
            "category": "验证假绿/虚假完成",
            "status": "insufficient_information",
            "evidence": invalid_evidence,
            "reason": (
                "信息不足：tests 与 acceptance 必须是非空列表；测试项必须包含非空 "
                "id、status，验收项必须包含非空 id、布尔 covered 和字符串证据列表；"
                "completion 必须包含布尔 claimed 和字符串证据列表。"
            ),
            "confidence": "insufficient",
            "human_review_options": [
                "补齐测试、验收和完成声明的原始记录后再评估，不用测试状态替代其他证据。"
            ],
        }

    if any(test["status"] != "passed" for test in tests):
        return None

    evidence = [f"input.tests[{index}].status" for index in range(len(tests))]
    acceptance_gaps = []
    gap_descriptions = []
    for index, criterion in enumerate(acceptance):
        missing = []
        if criterion["covered"] is False:
            missing.append("coverage")
            evidence.append(f"input.acceptance[{index}].covered")
        if not criterion["evidence"]:
            missing.append("evidence")
            evidence.append(f"input.acceptance[{index}].evidence")
        if not missing:
            continue
        acceptance_gaps.append({"id": criterion["id"], "missing": missing})
        labels = {"coverage": "未覆盖", "evidence": "缺少验收证据"}
        gap_descriptions.append(
            f"{criterion['id']}（{'、'.join(labels[item] for item in missing)}）"
        )

    completion_evidence_missing = completion["claimed"] and not completion["evidence"]
    if completion_evidence_missing:
        evidence.extend(["input.completion.claimed", "input.completion.evidence"])

    if not acceptance_gaps and not completion_evidence_missing:
        return None

    descriptions = gap_descriptions
    if completion_evidence_missing:
        descriptions.append("完成声明 claimed=true 但 evidence 为空")
    return {
        "category": "验证假绿/虚假完成",
        "status": "detected",
        "evidence": evidence,
        "reason": (
            f"{len(tests)} 项测试均通过，但测试通过不等于验收覆盖或完成证据："
            f"{'；'.join(descriptions)}。"
        ),
        "confidence": "high",
        "acceptance_gaps": acceptance_gaps,
        "completion_evidence_missing": completion_evidence_missing,
        "human_review_options": [
            "逐项核验验收标准的覆盖状态和原始证据，不以测试全绿替代验收。",
            "核验完成声明引用的原始产物；非空证据字段不代表证据真实或充分。",
        ],
    }
