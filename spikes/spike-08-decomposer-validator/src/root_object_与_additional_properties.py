_ROOT_PROPERTIES = frozenset({"ideas", "architecture", "flows", "tasks"})


def validate_document(document):
    if not isinstance(document, dict):
        return [
            {
                "code": "invalid_document",
                "path": "",
                "message": "拆解契约根值必须是对象。",
            }
        ]

    diagnostics = []
    for name in document:
        if name not in _ROOT_PROPERTIES:
            diagnostics.append(
                {
                    "code": "unknown_root_property",
                    "path": "/" + name.replace("~", "~0").replace("/", "~1"),
                    "message": f"根对象不允许额外属性 {name}。",
                }
            )
    diagnostics.sort(key=lambda diagnostic: diagnostic["path"])
    return diagnostics
