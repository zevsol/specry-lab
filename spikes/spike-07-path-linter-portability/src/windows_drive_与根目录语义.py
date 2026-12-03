MAX_PATH_CODE_POINTS = 4096


def _validate_path_bounds(path: str) -> None:
    path_length = len(path)
    if path_length == 0:
        raise ValueError("path 必须是非空 windows-drive-lexical 字符串。")
    if path_length > MAX_PATH_CODE_POINTS:
        raise ValueError(
            f"path 长度 {path_length} 超过本 Spike 的 "
            f"{MAX_PATH_CODE_POINTS} 个 Unicode code point 上限。"
        )


def classify_windows_drive_path(path: str) -> dict[str, str | bool]:
    _validate_path_bounds(path)
    drive = ""
    if (
        len(path) >= 2
        and path[1] == ":"
        and ("A" <= path[0] <= "Z" or "a" <= path[0] <= "z")
    ):
        drive = path[:2]

    root_start = len(drive)
    root = "\\" if path[root_start : root_start + 1] == "\\" else ""
    anchor = drive + root

    if drive and root:
        kind = "drive-absolute"
    elif drive:
        kind = "drive-relative"
    elif root:
        kind = "rooted-without-drive"
    else:
        kind = "relative"

    return {
        "drive": drive,
        "root": root,
        "anchor": anchor,
        "kind": kind,
        "remainder": path[len(anchor) :],
        "is_absolute": bool(drive and root),
    }


def _diagnostic(code: str, offset: int, detail: str) -> dict[str, str | int]:
    return {
        "code": code,
        "path": "path",
        "offset": offset,
        "message": f"path[{offset}]: {detail}",
    }


def diagnose_windows_drive_path(path: str) -> list[dict[str, str | int]]:
    path_length = len(path)
    if path_length == 0:
        return [
            _diagnostic(
                "empty_path",
                0,
                "path 为空，违反 windows-drive-lexical 输入必须是非空路径的约束。",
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

    diagnostics: list[dict[str, str | int]] = []
    classification = classify_windows_drive_path(path)
    anchor = classification["anchor"]
    remainder = classification["remainder"]
    remainder_start = len(anchor)

    if remainder.endswith("\\"):
        diagnostics.append(
            _diagnostic(
                "trailing_separator",
                len(path) - 1,
                f"path 去掉 anchor '{anchor}' 后的 remainder 为 '{remainder}'，"
                "以反斜杠结尾并产生空尾段，违反 remainder 要么为空，"
                "要么由非空普通段以单个反斜杠连接的约束。",
            )
        )

    segment_start = remainder_start
    for offset in range(remainder_start, len(path)):
        if path[offset] != "\\":
            continue
        if offset == segment_start:
            diagnostics.append(
                _diagnostic(
                    "empty_segment",
                    offset,
                    "path 的 remainder 包含由连续反斜杠产生的空段，"
                    "违反 remainder 要么为空，要么由非空普通段以单个反斜杠连接的约束。",
                )
            )
        segment_start = offset + 1

    return sorted(
        diagnostics,
        key=lambda diagnostic: (
            diagnostic["offset"],
            diagnostic["code"],
            diagnostic["message"],
        ),
    )
