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
