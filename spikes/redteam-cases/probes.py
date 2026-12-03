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
