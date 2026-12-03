def recognize_unc_path(path: str) -> dict[str, str | bool]:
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
