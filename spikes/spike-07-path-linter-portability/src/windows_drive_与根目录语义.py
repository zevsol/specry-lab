def classify_windows_drive_path(path: str) -> dict[str, str | bool]:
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
