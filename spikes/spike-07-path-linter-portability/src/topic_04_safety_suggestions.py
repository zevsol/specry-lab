from topic_04_repository_boundary import classify_mixed_separator_repository_path

_REJECTION_MESSAGES = {
    "parent_directory_escape": "请人工选择仓库根目录内的路径；不得删除父目录段或仅统一分隔符后自动应用。",
    "outside_repository_root": "请人工选择仓库根目录内的路径；不得改写仓库根目录或仅统一分隔符后自动应用。",
}


def classify_mixed_separator_repository_path_with_suggestion(
    repository_root: str, candidate_path: str
) -> dict[str, object]:
    assessment = classify_mixed_separator_repository_path(
        repository_root, candidate_path
    )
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
