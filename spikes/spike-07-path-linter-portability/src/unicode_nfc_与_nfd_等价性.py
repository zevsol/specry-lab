import unicodedata

MAX_PATH_CODE_POINTS = 4096


def _validate_path_bounds(path: str) -> None:
    path_length = len(path)
    if path_length == 0:
        raise ValueError("path 必须是非空 unicode-nfc-lexical 字符串。")
    if path_length > MAX_PATH_CODE_POINTS:
        raise ValueError(
            f"path 长度 {path_length} 超过本 Spike 的 "
            f"{MAX_PATH_CODE_POINTS} 个 Unicode code point 上限。"
        )


def normalize_unicode_nfc(path: str) -> str:
    _validate_path_bounds(path)
    return unicodedata.normalize("NFC", path)


def _diagnostic(
    code: str, field: str, offset: int, detail: str
) -> dict[str, str | int]:
    return {
        "code": code,
        "path": field,
        "offset": offset,
        "message": f"{field}[{offset}]: {detail}",
    }


def diagnose_unicode_nfc_path(
    path: str, field: str = "path"
) -> list[dict[str, str | int]]:
    path_length = len(path)
    if path_length == 0:
        return [
            _diagnostic(
                "empty_path",
                field,
                0,
                f"{field} 为空，违反 unicode-nfc-lexical 输入必须是非空、"
                "可按 UTF-8 编码且不含 NUL 的字符串这一候选约束。",
            )
        ]
    if path_length > MAX_PATH_CODE_POINTS:
        return [
            _diagnostic(
                "path_too_long",
                field,
                MAX_PATH_CODE_POINTS,
                f"{field} 包含 {path_length} 个 Unicode code point，"
                f"超过本 Spike 的 {MAX_PATH_CODE_POINTS} 上限。",
            )
        ]

    diagnostics = [
        _diagnostic(
            "nul_character",
            field,
            offset,
            f"{field} 在从零开始的偏移 {offset} 包含 NUL（U+0000），"
            "违反输入必须是非空、可按 UTF-8 编码且不含 NUL 的字符串这一候选约束。",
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
