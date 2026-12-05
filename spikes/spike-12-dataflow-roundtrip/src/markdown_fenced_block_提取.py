"""Deterministic extraction for the spike's narrow fenced-block subset."""


def _without_lf(line: str) -> str:
    return line[:-1] if line.endswith("\n") else line


def _opening_info(line: str) -> str | None:
    body = _without_lf(line)
    if not body.startswith("```"):
        return None
    info = body[3:]
    if "`" in info:
        return None
    return info.strip(" \t")


def _is_closing_fence(line: str) -> bool:
    body = _without_lf(line)
    return body.startswith("```") and not body[3:].strip(" \t")


def extract_fenced_blocks(source: str) -> tuple[dict[str, object], ...]:
    lines = source.splitlines(keepends=True)
    blocks = []
    info = None
    start_line = 0
    content_start = 0

    for index, line in enumerate(lines):
        if info is None:
            opening_info = _opening_info(line)
            if opening_info is not None:
                info = opening_info
                start_line = index + 1
                content_start = index + 1
        elif _is_closing_fence(line):
            blocks.append(
                {
                    "info": info,
                    "content": "".join(lines[content_start:index]),
                    "start_line": start_line,
                    "end_line": index + 1,
                }
            )
            info = None

    if info is not None:
        raise ValueError(f"unclosed fenced block starting at line {start_line}")

    return tuple(blocks)
