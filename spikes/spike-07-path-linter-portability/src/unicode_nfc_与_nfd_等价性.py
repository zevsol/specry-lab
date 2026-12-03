import unicodedata


def normalize_unicode_nfc(path: str) -> str:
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
