def normalize_mixed_separators(path: str) -> str:
    return path.replace("\\", "/")


def _diagnostic(code: str, offset: int, detail: str) -> dict[str, str | int]:
    return {
        "code": code,
        "path": "path",
        "offset": offset,
        "message": f"path[{offset}]: {detail}",
    }


def diagnose_mixed_separator_path(path: str) -> list[dict[str, str | int]]:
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
