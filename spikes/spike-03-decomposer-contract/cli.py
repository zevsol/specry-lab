"""Command-line interface for the experimental decomposer contract validator."""

import json
from pathlib import Path
import sys

from validator import validate_document


def _output(diagnostics):
    payload = {"diagnostics": diagnostics}
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def _input_diagnostic(code, message):
    return [{"code": code, "path": "", "message": message}]


def main(argv=None):
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) != 1:
        _output(
            _input_diagnostic(
                "invalid_arguments",
                "用法：python cli.py <fixture.json>。",
            )
        )
        return 2

    try:
        with Path(arguments[0]).open(encoding="utf-8") as stream:
            document = json.load(stream)
    except json.JSONDecodeError as error:
        _output(
            _input_diagnostic(
                "invalid_json",
                f"输入不是有效 JSON；解析失败位于第 {error.lineno} 行第 {error.colno} 列。",
            )
        )
        return 2
    except (OSError, UnicodeError):
        _output(_input_diagnostic("input_error", "无法按 UTF-8 读取输入文件。"))
        return 2

    diagnostics = validate_document(document)
    _output(diagnostics)
    return 1 if diagnostics else 0


if __name__ == "__main__":
    sys.exit(main())
