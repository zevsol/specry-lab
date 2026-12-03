"""Isolated recovery preflight for YAML multiformat round trips."""

import json

import yaml
from yaml.nodes import MappingNode, Node, ScalarNode, SequenceNode

from yaml_canonicalization import CanonicalizationError, Diagnostic
from yaml_multiformat_roundtrip import RoundTripResult, round_trip


class RecoveryError(CanonicalizationError):
    pass


def recover_round_trip(source: bytes) -> RoundTripResult:
    text = _decode_utf8(source)
    _validate_source(text)
    return round_trip(text)


def _decode_utf8(source: bytes) -> str:
    try:
        return source.decode("utf-8")
    except UnicodeDecodeError as error:
        diagnostic = Diagnostic(
            code="invalid-utf8",
            path="$",
            message=f"input is not valid UTF-8 at zero-based byte offset {error.start}",
        )
        raise RecoveryError((diagnostic,)) from None


def _validate_source(text: str) -> None:
    loader = yaml.SafeLoader(text)
    try:
        node = loader.get_single_node()
        if node is None:
            return

        duplicates = _duplicate_key_diagnostics(loader, node)
        if duplicates:
            raise RecoveryError(duplicates)

        document = loader.construct_document(node)
        locations: dict[str, tuple[int, int]] = {}
        _index_locations(node, "$", locations, set())
        link_diagnostics = _link_diagnostics(document, locations)
        if link_diagnostics:
            raise RecoveryError(link_diagnostics)
    except yaml.MarkedYAMLError as error:
        mark = error.problem_mark or error.context_mark
        diagnostic = Diagnostic(
            code="invalid-yaml",
            path="$",
            message="invalid YAML syntax",
            line=mark.line + 1 if mark else None,
            column=mark.column + 1 if mark else None,
        )
        raise RecoveryError((diagnostic,)) from None
    except yaml.YAMLError:
        raise RecoveryError(
            (Diagnostic("invalid-yaml", "$", "invalid YAML syntax"),)
        ) from None
    finally:
        loader.dispose()


def _duplicate_key_diagnostics(
    loader: yaml.SafeLoader,
    node: Node,
    path: str = "$",
    seen: set[int] | None = None,
) -> list[Diagnostic]:
    if seen is None:
        seen = set()
    if id(node) in seen:
        return []
    seen.add(id(node))

    diagnostics: list[Diagnostic] = []
    if isinstance(node, MappingNode):
        keys = set()
        for key_node, value_node in node.value:
            identity = _scalar_key_identity(loader, key_node)
            if identity is not None:
                if identity in keys:
                    mark = key_node.start_mark
                    diagnostics.append(
                        Diagnostic(
                            code="duplicate-key",
                            path=path,
                            message=(
                                "duplicate mapping key "
                                + json.dumps(key_node.value, ensure_ascii=False)
                            ),
                            line=mark.line + 1,
                            column=mark.column + 1,
                        )
                    )
                else:
                    keys.add(identity)
            child_path = (
                _mapping_path(path, key_node.value)
                if isinstance(key_node, ScalarNode)
                else path
            )
            diagnostics.extend(
                _duplicate_key_diagnostics(loader, value_node, child_path, seen)
            )
    elif isinstance(node, SequenceNode):
        for index, child in enumerate(node.value):
            diagnostics.extend(
                _duplicate_key_diagnostics(loader, child, f"{path}[{index}]", seen)
            )
    return diagnostics


def _scalar_key_identity(loader: yaml.SafeLoader, node: Node):
    if not isinstance(node, ScalarNode):
        return None
    key = loader.construct_object(node, deep=True)
    try:
        hash(key)
    except TypeError:
        return None
    return type(key), key


def _index_locations(
    node: Node,
    path: str,
    locations: dict[str, tuple[int, int]],
    seen: set[int],
) -> None:
    if id(node) in seen:
        return
    seen.add(id(node))
    locations[path] = (node.start_mark.line + 1, node.start_mark.column + 1)

    if isinstance(node, MappingNode):
        for key_node, value_node in node.value:
            child_path = (
                _mapping_path(path, key_node.value)
                if isinstance(key_node, ScalarNode)
                else path
            )
            _index_locations(value_node, child_path, locations, seen)
    elif isinstance(node, SequenceNode):
        for index, child in enumerate(node.value):
            _index_locations(child, f"{path}[{index}]", locations, seen)


def _link_diagnostics(
    document: object,
    locations: dict[str, tuple[int, int]],
) -> list[Diagnostic]:
    if not isinstance(document, dict):
        return []
    nodes = document.get("nodes")
    links = document.get("links")
    if not isinstance(nodes, list) or not isinstance(links, list):
        return []

    node_ids = {
        node["id"]
        for node in nodes
        if isinstance(node, dict)
        and isinstance(node.get("id"), str)
        and node["id"]
    }
    diagnostics: list[Diagnostic] = []
    for index, link in enumerate(links):
        if not isinstance(link, dict):
            continue
        for field in ("source", "target"):
            reference = link.get(field)
            if (
                not isinstance(reference, str)
                or not reference
                or reference in node_ids
            ):
                continue
            path = _mapping_path(f"{_mapping_path('$', 'links')}[{index}]", field)
            line, column = locations.get(path, (None, None))
            diagnostics.append(
                Diagnostic(
                    code=f"missing-link-{field}",
                    path=path,
                    message=(
                        f"link {field} "
                        + json.dumps(reference, ensure_ascii=False)
                        + " does not match any node ID"
                    ),
                    line=line,
                    column=column,
                )
            )
    return diagnostics


def _mapping_path(path: str, key: str) -> str:
    return f"{path}[{json.dumps(key, ensure_ascii=False)}]"
