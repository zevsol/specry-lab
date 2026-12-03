"""Isolated YAML canonicalization prototype."""

import yaml


def canonicalize(source: str) -> str:
    document = yaml.safe_load(source)
    return yaml.safe_dump(
        document,
        allow_unicode=True,
        sort_keys=True,
        line_break="\n",
    )
