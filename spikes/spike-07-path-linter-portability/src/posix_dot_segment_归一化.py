def normalize_posix_dot_segments(path: str) -> str:
    segments: list[str] = []
    for segment in path.split("/"):
        if segment == ".":
            continue
        if segment == ".." and segments and segments[-1] != "..":
            segments.pop()
        else:
            segments.append(segment)
    return "/".join(segments) or "."


def _diagnostic(code: str, offset: int, detail: str) -> dict[str, str | int]:
    return {
        "code": code,
        "path": "path",
        "offset": offset,
        "message": f"path[{offset}]: {detail}",
    }


def diagnose_posix_path(path: str) -> list[dict[str, str | int]]:
    diagnostics: list[dict[str, str | int]] = []
    if path.startswith("/"):
        diagnostics.append(
            _diagnostic(
                "absolute_path",
                0,
                "path 以 '/' 开头，违反 relative-posix 输入必须是不以 '/' 开头的非空相对路径的约束。",
            )
        )
    for offset, character in enumerate(path):
        if character == "\\":
            diagnostics.append(
                _diagnostic(
                    "backslash_not_allowed",
                    offset,
                    "path 包含反斜杠，违反 relative-posix 输入不得包含 '\\' 的约束。",
                )
            )
    return sorted(
        diagnostics,
        key=lambda diagnostic: (
            diagnostic["offset"],
            diagnostic["code"],
            diagnostic["message"],
        ),
    )
