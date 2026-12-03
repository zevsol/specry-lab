from pathlib import PureWindowsPath

from posix_dot_segment_归一化 import normalize_posix_dot_segments


def classify_windows_repository_path(
    repository_root: str, candidate_path: str
) -> dict[str, str | None]:
    root = PureWindowsPath(repository_root)
    candidate = PureWindowsPath(candidate_path)
    try:
        relative_input = candidate.relative_to(root).as_posix()
    except ValueError:
        return {
            "decision": "reject",
            "reason": "outside_repository_root",
            "normalized_relative": None,
        }

    normalized = normalize_posix_dot_segments(relative_input).replace("/", "\\")
    if normalized == ".." or normalized.startswith("..\\"):
        return {
            "decision": "reject",
            "reason": "parent_directory_escape",
            "normalized_relative": normalized,
        }
    return {
        "decision": "allow",
        "reason": "within_repository_root",
        "normalized_relative": normalized,
    }
