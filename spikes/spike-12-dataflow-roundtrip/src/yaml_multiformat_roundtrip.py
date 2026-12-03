"""Isolated YAML -> JSON -> Markdown -> YAML round-trip prototype."""

import json
import math
from dataclasses import dataclass

import yaml

from yaml_canonicalization import Diagnostic

_MARKDOWN_PREFIX = "# Dataflow document\n\n```json\n"
_MARKDOWN_SUFFIX = "```\n"


@dataclass(frozen=True)
class SemanticDifference:
    code: str
    path: str
    message: str


@dataclass(frozen=True)
class RoundTripResult:
    json_text: str
    markdown_text: str
    yaml_text: str
    document: object
    differences: tuple[SemanticDifference, ...]


class RoundTripError(ValueError):
    def __init__(self, diagnostic: Diagnostic):
        self.diagnostics = (diagnostic,)
        super().__init__(str(diagnostic))


def round_trip(source: str) -> RoundTripResult:
    source_document = _load_yaml(source)
    json_document = _to_json_value(source_document)
    json_text = json.dumps(
        json_document,
        ensure_ascii=False,
        allow_nan=False,
        indent=2,
        sort_keys=True,
    ) + "\n"
    markdown_text = _MARKDOWN_PREFIX + json_text + _MARKDOWN_SUFFIX
    markdown_payload = markdown_text[len(_MARKDOWN_PREFIX) : -len(_MARKDOWN_SUFFIX)]
    returned_document = json.loads(markdown_payload)
    yaml_text = yaml.safe_dump(
        returned_document,
        allow_unicode=True,
        sort_keys=True,
        line_break="\n",
    )
    return RoundTripResult(
        json_text=json_text,
        markdown_text=markdown_text,
        yaml_text=yaml_text,
        document=returned_document,
        differences=compare_semantics(source_document, returned_document),
    )


def compare_semantics(before: object, after: object) -> tuple[SemanticDifference, ...]:
    differences = tuple(_diff(before, after, "$"))
    return tuple(sorted(differences, key=lambda item: (item.path, item.code, item.message)))


def _load_yaml(source: str) -> object:
    try:
        return yaml.safe_load(source)
    except yaml.MarkedYAMLError as error:
        mark = error.problem_mark or error.context_mark
        diagnostic = Diagnostic(
            code="invalid-yaml",
            path="$",
            message="invalid YAML syntax",
            line=mark.line + 1 if mark else None,
            column=mark.column + 1 if mark else None,
        )
        raise RoundTripError(diagnostic) from None
    except yaml.YAMLError:
        raise RoundTripError(Diagnostic("invalid-yaml", "$", "invalid YAML syntax")) from None


def _to_json_value(value: object, path: str = "$") -> object:
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if math.isfinite(value):
            return value
        raise RoundTripError(
            Diagnostic("non-finite-number", path, "non-finite numbers are not valid JSON values")
        )
    if isinstance(value, list):
        return [
            _to_json_value(item, f"{path}[{index}]")
            for index, item in enumerate(value)
        ]
    if isinstance(value, dict):
        converted = {}
        for key, item in value.items():
            json_key = _json_key(key, path)
            if json_key in converted:
                rendered_key = json.dumps(json_key, ensure_ascii=False)
                raise RoundTripError(
                    Diagnostic(
                        "json-key-collision",
                        path,
                        f"multiple YAML mapping keys become JSON object key {rendered_key}",
                    )
                )
            converted[json_key] = _to_json_value(item, _mapping_path(path, json_key))
        return converted
    raise RoundTripError(
        Diagnostic(
            "unsupported-yaml-type",
            path,
            f"YAML value type {type(value).__name__} is not supported by this prototype",
        )
    )


def _json_key(key: object, path: str) -> str:
    if isinstance(key, str):
        return key
    if key is None:
        return "null"
    if isinstance(key, bool):
        return "true" if key else "false"
    if isinstance(key, int):
        return str(key)
    raise RoundTripError(
        Diagnostic(
            "unsupported-mapping-key",
            path,
            f"YAML mapping key type {type(key).__name__} is not supported by this prototype",
        )
    )


def _diff(before: object, after: object, path: str):
    if type(before) is not type(after):
        yield SemanticDifference(
            "type-changed",
            path,
            f"value type changed from {type(before).__name__} to {type(after).__name__}",
        )
        return

    if isinstance(before, dict):
        consumed = set()
        for key, before_value in before.items():
            json_key = key if isinstance(key, str) else _json_key(key, path)
            child_path = _mapping_path(path, json_key)
            if json_key not in after:
                yield SemanticDifference(
                    "mapping-key-removed",
                    child_path,
                    "mapping key was removed from the returned document",
                )
                continue
            consumed.add(json_key)
            if not isinstance(key, str):
                yield SemanticDifference(
                    "mapping-key-type-changed",
                    child_path,
                    f"mapping key type changed from {type(key).__name__} to str",
                )
            yield from _diff(before_value, after[json_key], child_path)
        for key in after:
            if key not in consumed:
                yield SemanticDifference(
                    "mapping-key-added",
                    _mapping_path(path, key),
                    "mapping key was added to the returned document",
                )
        return

    if isinstance(before, list):
        common_length = min(len(before), len(after))
        for index in range(common_length):
            yield from _diff(before[index], after[index], f"{path}[{index}]")
        for index in range(common_length, len(before)):
            yield SemanticDifference(
                "sequence-item-removed",
                f"{path}[{index}]",
                "sequence item was removed from the returned document",
            )
        for index in range(common_length, len(after)):
            yield SemanticDifference(
                "sequence-item-added",
                f"{path}[{index}]",
                "sequence item was added to the returned document",
            )
        return

    if before != after:
        yield SemanticDifference(
            "value-changed",
            path,
            f"value changed from {before!r} to {after!r}",
        )


def _mapping_path(path: str, key: str) -> str:
    return f"{path}[{json.dumps(key, ensure_ascii=False)}]"
