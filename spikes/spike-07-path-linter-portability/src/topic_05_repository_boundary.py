from topic_01_repository_boundary import classify_repository_path
from url_percent_escape_解码策略 import decode_url_percent_escapes


def classify_url_percent_escape_repository_path(
    repository_root: str, candidate_path: str
) -> dict[str, str | None]:
    return classify_repository_path(
        decode_url_percent_escapes(repository_root),
        decode_url_percent_escapes(candidate_path),
    )
