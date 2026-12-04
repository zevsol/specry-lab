MAX_PATH_CODE_POINTS = 4096


def _validate_path_bounds(path: str) -> None:
    path_length = len(path)
    if path_length == 0:
        raise ValueError("path 必须是非空 mixed-separator-lexical 字符串。")
    if path_length > MAX_PATH_CODE_POINTS:
        raise ValueError(
            f"path 长度 {path_length} 超过本 Spike 的 "
            f"{MAX_PATH_CODE_POINTS} 个 Unicode code point 上限。"
        )


def normalize_mixed_separators(path: str) -> str:
    _validate_path_bounds(path)
    return path.replace("\\", "/")


def _diagnostic(code: str, offset: int, detail: str) -> dict[str, str | int]:
    return {
        "code": code,
        "path": "path",
        "offset": offset,
        "message": f"path[{offset}]: {detail}",
    }


def diagnose_mixed_separator_path(path: str) -> list[dict[str, str | int]]:
    path_length = len(path)
    if path_length == 0:
        return [
            _diagnostic(
                "empty_path",
                0,
                "path 为空，违反 mixed-separator-lexical "
                "输入必须是非空且不含 NUL 的字符串的约束。",
            )
        ]
    if path_length > MAX_PATH_CODE_POINTS:
        return [
            _diagnostic(
                "path_too_long",
                MAX_PATH_CODE_POINTS,
                f"path 包含 {path_length} 个 Unicode code point，"
                f"超过本 Spike 的 {MAX_PATH_CODE_POINTS} 上限。",
            )
        ]

    diagnostics = [
        _diagnostic(
            "nul_character",
            offset,
            "path 包含 NUL（U+0000），违反 mixed-separator-lexical "
            "输入必须是非空且不含 NUL 的字符串的约束。",
        )
        for offset, character in enumerate(path)
        if character == "\0"
    ]
    return sorted(
        diagnostics,
        key=lambda diagnostic: (
            diagnostic["offset"],
            diagnostic["code"],
            diagnostic["message"],
        ),
    )
