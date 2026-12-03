"""Replaceable Phase-0 prototype for duplicate mapping key detection."""

from dataclasses import dataclass, field

import yaml
from yaml.nodes import MappingNode, Node, ScalarNode, SequenceNode


@dataclass(frozen=True)
class Diagnostic:
    code: str
    path: str
    message: str
    source: str
    line: int
    column: int

    def __str__(self) -> str:
        return (
            f"{self.source}:{self.line}:{self.column}: "
            f"{self.path}: {self.code}: {self.message}"
        )


@dataclass
class LoadResult:
    valid: bool | None = None
    document: object = None
    diagnostics: list[Diagnostic] = field(default_factory=list)


def load_document(yaml_text: str, source: str) -> LoadResult:
    loader = yaml.SafeLoader(yaml_text)
    try:
        node = loader.get_single_node()
        if node is None:
            return LoadResult(valid=True)

        diagnostic = _find_duplicate_key(node, "", source)
        if diagnostic is not None:
            return LoadResult(valid=False, diagnostics=[diagnostic])

        return LoadResult(valid=True, document=loader.construct_document(node))
    finally:
        loader.dispose()


def _find_duplicate_key(
    node: Node, path: str, source: str
) -> Diagnostic | None:
    if isinstance(node, MappingNode):
        seen: dict[str, ScalarNode] = {}
        for key_node, value_node in node.value:
            key_path = path
            if (
                isinstance(key_node, ScalarNode)
                and key_node.tag == "tag:yaml.org,2002:str"
                and key_node.style is None
            ):
                key = key_node.value
                key_path = f"{path}.{key}" if path else key
                first_key_node = seen.get(key)
                if first_key_node is not None:
                    first_mark = first_key_node.start_mark
                    second_mark = key_node.start_mark
                    return Diagnostic(
                        code="duplicate-mapping-key",
                        path=key_path,
                        message=(
                            f"duplicate mapping key {key!r} at {key_path}; "
                            f"first defined at "
                            f"{first_mark.line + 1}:{first_mark.column + 1}"
                        ),
                        source=source,
                        line=second_mark.line + 1,
                        column=second_mark.column + 1,
                    )
                seen[key] = key_node

            diagnostic = _find_duplicate_key(value_node, key_path, source)
            if diagnostic is not None:
                return diagnostic
    elif isinstance(node, SequenceNode):
        for index, item in enumerate(node.value):
            item_path = f"{path}[{index}]" if path else f"[{index}]"
            diagnostic = _find_duplicate_key(item, item_path, source)
            if diagnostic is not None:
                return diagnostic

    return None
