"""Isolated JSON -> YAML -> Markdown fenced YAML -> JSON round-trip prototype."""

import json
import math
from dataclasses import dataclass

import yaml

from json_canonicalization import CanonicalizationError, Diagnostic, canonicalize
from yaml_multiformat_roundtrip import SemanticDifference, compare_semantics

_MARKDOWN_PREFIX = "# Dataflow document\n\n```yaml\n"
_MARKDOWN_SUFFIX = "```\n"


@dataclass(frozen=True)
class RoundTripResult:
    yaml_text: str
    markdown_text: str
    json_text: str
    document: object
    differences: tuple[SemanticDifference, ...]


def round_trip(source: str) -> RoundTripResult:
    source_document = json.loads(canonicalize(source))
    _reject_non_finite_numbers(source_document)
    yaml_text = yaml.safe_dump(
        source_document,
        allow_unicode=True,
        sort_keys=True,
        line_break="\n",
    )
    markdown_text = _MARKDOWN_PREFIX + yaml_text + _MARKDOWN_SUFFIX
    markdown_payload = markdown_text[len(_MARKDOWN_PREFIX) : -len(_MARKDOWN_SUFFIX)]
    returned_document = yaml.safe_load(markdown_payload)
    json_text = json.dumps(
        returned_document,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ) + "\n"
    return RoundTripResult(
        yaml_text=yaml_text,
        markdown_text=markdown_text,
        json_text=json_text,
        document=returned_document,
        differences=compare_semantics(source_document, returned_document),
    )


def _reject_non_finite_numbers(value: object, path: str = "$") -> None:
    if isinstance(value, float) and not math.isfinite(value):
        raise CanonicalizationError(
            (
                Diagnostic(
                    code="non-finite-number",
                    path=path,
                    message=(
                        "non-finite numbers are not supported by this round-trip prototype"
                    ),
                ),
            )
        )
    if isinstance(value, list):
        for index, item in enumerate(value):
            _reject_non_finite_numbers(item, f"{path}[{index}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            child_path = f"{path}[{json.dumps(key, ensure_ascii=False)}]"
            _reject_non_finite_numbers(item, child_path)
