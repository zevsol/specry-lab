from topic_03_repository_boundary import classify_unc_repository_path

_REJECTION_MESSAGES = {
    "parent_directory_escape": "请人工选择仓库根目录内的路径；不得删除父目录段后自动应用。",
    "outside_repository_root": "请人工选择仓库根目录内的路径；不得改写 UNC server、share 或仓库根目录后自动应用。",
}


def classify_unc_repository_path_with_suggestion(
    repository_root: str, candidate_path: str
) -> dict[str, object]:
    assessment = classify_unc_repository_path(repository_root, candidate_path)
    suggestion = None
    if assessment["decision"] == "reject":
        suggestion = {
            "kind": "manual",
            "action": "choose_path_within_repository_root",
            "message": _REJECTION_MESSAGES[assessment["reason"]],
            "replacement_path": None,
        }
    return {
        "candidate": candidate_path,
        **assessment,
        "suggestion": suggestion,
    }
