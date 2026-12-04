import argparse
import json
from pathlib import Path
import sys

from topic_03_cross_field import validate_document


def _pointer(parts):
    return "".join(
        "/" + str(part).replace("~", "~0").replace("/", "~1") for part in parts
    )


def _line_column(source, index):
    line = source.count("\n", 0, index) + 1
    line_start = source.rfind("\n", 0, index) + 1
    return line, index - line_start + 1


def _value_locations(source):
    decoder = json.JSONDecoder()
    locations = {}

    def skip_whitespace(index):
        while index < len(source) and source[index] in " \t\n\r":
            index += 1
        return index

    def index_value(index, parts):
        index = skip_whitespace(index)
        locations[_pointer(parts)] = _line_column(source, index)

        if source[index] == "{":
            index = skip_whitespace(index + 1)
            if source[index] == "}":
                return index + 1
            while True:
                key, key_end = decoder.raw_decode(source, index)
                index = skip_whitespace(key_end)
                index = index_value(index + 1, parts + (key,))
                index = skip_whitespace(index)
                if source[index] == "}":
                    return index + 1
                index = skip_whitespace(index + 1)

        if source[index] == "[":
            index = skip_whitespace(index + 1)
            if source[index] == "]":
                return index + 1
            item = 0
            while True:
                index = index_value(index, parts + (item,))
                index = skip_whitespace(index)
                if source[index] == "]":
                    return index + 1
                index = skip_whitespace(index + 1)
                item += 1

        _, end = decoder.raw_decode(source, index)
        return end

    index_value(0, ())
    return locations


def locate_diagnostics(source, diagnostics):
    locations = _value_locations(source)
    located = []
    for diagnostic in diagnostics:
        line, column = locations.get(diagnostic["path"], (None, None))
        located.append({**diagnostic, "line": line, "column": column})
    return located


def render_text(diagnostics):
    if not diagnostics:
        return "valid\n"
    lines = []
    for diagnostic in diagnostics:
        line = diagnostic["line"] if diagnostic["line"] is not None else "?"
        column = diagnostic["column"] if diagnostic["column"] is not None else "?"
        path = diagnostic["path"] or "<root>"
        lines.append(
            f"{line}:{column} {diagnostic['code']} {path} {diagnostic['message']}\n"
        )
    return "".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--format", choices=("json", "text"), default="text")
    args = parser.parse_args(argv)

    source = args.input.read_text(encoding="utf-8")
    try:
        document = json.loads(source)
    except json.JSONDecodeError as error:
        diagnostics = [
            {
                "code": "invalid_json",
                "path": "",
                "message": error.msg,
                "line": error.lineno,
                "column": error.colno,
            }
        ]
        exit_code = 2
    else:
        diagnostics = locate_diagnostics(source, validate_document(document))
        exit_code = 1 if diagnostics else 0

    if args.format == "json":
        json.dump(
            {
                "format": "spike-08-topic-03-diagnostics-v1",
                "valid": not diagnostics,
                "diagnostics": diagnostics,
            },
            sys.stdout,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        sys.stdout.write("\n")
    else:
        sys.stdout.write(render_text(diagnostics))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
