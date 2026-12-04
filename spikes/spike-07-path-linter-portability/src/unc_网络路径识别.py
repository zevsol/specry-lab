MAX_PATH_CODE_POINTS = 4096


def _validate_path_bounds(path: str) -> None:
    path_length = len(path)
    if path_length == 0:
        raise ValueError("path 必须是非空 unc-lexical 字符串。")
    if path_length > MAX_PATH_CODE_POINTS:
        raise ValueError(
            f"path 长度 {path_length} 超过本 Spike 的 "
            f"{MAX_PATH_CODE_POINTS} 个 Unicode code point 上限。"
        )


def recognize_unc_path(path: str) -> dict[str, str | bool]:
    _validate_path_bounds(path)
    parts = path[2:].split("\\", 2)
    server, share = parts[:2]
    remainder = parts[2] if len(parts) == 3 else ""
    return {
        "server": server,
        "share": share,
        "anchor": "\\\\" + server + "\\" + share,
        "remainder": remainder,
        "kind": "unc-path" if remainder else "unc-share-root",
        "is_absolute": True,
    }


def _diagnostic(code: str, offset: int, detail: str) -> dict[str, str | int]:
    return {
        "code": code,
        "path": "path",
        "offset": offset,
        "message": f"path[{offset}]: {detail}",
    }


def diagnose_unc_path(path: str) -> list[dict[str, str | int]]:
    path_length = len(path)
    if path_length == 0:
        return [
            _diagnostic(
                "empty_path",
                0,
                "path 为空，违反 unc-lexical 输入必须是非空路径的约束。",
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

    parts = path[2:].split("\\", 2)
    server, share = parts[:2]
    if not share:
        share_offset = len(server) + 3
        return [
            _diagnostic(
                "empty_share",
                share_offset,
                "path 中 server 后连续出现两个反斜杠，使 share 为空，"
                "违反 unc-lexical 要求非空 server、单个反斜杠、非空 share 依次排列的约束。",
            )
        ]

    diagnostics: list[dict[str, str | int]] = []
    anchor = "\\\\" + server + "\\" + share
    remainder = parts[2] if len(parts) == 3 else ""
    remainder_start = len(anchor) + 1 if len(parts) == 3 else len(anchor)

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
