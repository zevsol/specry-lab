from topic_01_repository_boundary import classify_repository_path
from 混合斜杠规范化 import normalize_mixed_separators


def classify_mixed_separator_repository_path(
    repository_root: str, candidate_path: str
) -> dict[str, str | None]:
    return classify_repository_path(
        normalize_mixed_separators(repository_root),
        normalize_mixed_separators(candidate_path),
    )
