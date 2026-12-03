"""Replaceable Phase-0 prototype for alias traversal limits."""

from dataclasses import dataclass, field

import yaml
from yaml.events import (
    AliasEvent,
    MappingEndEvent,
    MappingStartEvent,
    ScalarEvent,
    SequenceEndEvent,
    SequenceStartEvent,
)
from yaml.scanner import ScannerError

from 重复_mapping_key_的拒绝与定位 import INPUT_BYTE_LIMIT, diagnostic_value


class _UnicodeAnchorSafeLoader(yaml.SafeLoader):
    def scan_anchor(self, token_class):
        start_mark = self.get_mark()
        name = "alias" if self.peek() == "*" else "anchor"
        self.forward()
        length = 0
        char = self.peek(length)
        while char.isalnum() or char in "-_":
            length += 1
            char = self.peek(length)
        if not length:
            raise ScannerError(
                f"while scanning an {name}",
                start_mark,
                "expected alphabetic or numeric character, but found %r" % char,
                self.get_mark(),
            )
        value = self.prefix(length)
        self.forward(length)
        char = self.peek()
        if char not in "\0 \t\r\n\x85\u2028\u2029?:,]}%@`":
            raise ScannerError(
                f"while scanning an {name}",
                start_mark,
                "expected alphabetic or numeric character, but found %r" % char,
                self.get_mark(),
            )
        end_mark = self.get_mark()
        return token_class(value, start_mark, end_mark)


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


@dataclass(frozen=True)
class _NodeMetrics:
    depth: int = 0
    expansions: int = 0


@dataclass
class _Traversal:
    source: str
    max_alias_depth: int
    max_alias_expansions: int
    anchors: dict[str, _NodeMetrics] = field(default_factory=dict)
    expansions: int = 0
    diagnostics: list[Diagnostic] = field(default_factory=list)


def load_document(
    yaml_text: str,
    source: str,
    *,
    max_alias_depth: int,
    max_alias_expansions: int,
) -> LoadResult:
    if len(yaml_text.encode("utf-8")) > INPUT_BYTE_LIMIT:
        return LoadResult(
            valid=False,
            diagnostics=[
                Diagnostic(
                    code="input-too-large",
                    path="",
                    message=f"input exceeds {INPUT_BYTE_LIMIT}-byte limit",
                    source=source,
                    line=1,
                    column=1,
                )
            ],
        )

    traversal = _Traversal(source, max_alias_depth, max_alias_expansions)
    loader = _UnicodeAnchorSafeLoader(yaml_text)
    try:
        loader.get_event()
        loader.get_event()
        _walk_node(loader, "", traversal)
    except yaml.YAMLError as error:
        return LoadResult(
            valid=False, diagnostics=[_invalid_yaml_diagnostic(error, source)]
        )
    finally:
        loader.dispose()

    if traversal.diagnostics:
        traversal.diagnostics.sort(
            key=lambda item: (
                item.line,
                item.column,
                item.path,
                item.code,
                item.message,
            )
        )
        return LoadResult(valid=False, diagnostics=traversal.diagnostics)

    loader = _UnicodeAnchorSafeLoader(yaml_text)
    try:
        document = loader.get_single_data()
    except yaml.YAMLError as error:
        return LoadResult(
            valid=False, diagnostics=[_invalid_yaml_diagnostic(error, source)]
        )
    finally:
        loader.dispose()
    return LoadResult(valid=True, document=document)


def _walk_node(
    loader: yaml.SafeLoader, path: str, traversal: _Traversal
) -> _NodeMetrics:
    event = loader.get_event()
    if isinstance(event, AliasEvent):
        return _follow_alias(event, path, traversal)
    if isinstance(event, ScalarEvent):
        metrics = _NodeMetrics()
        if event.anchor is not None:
            traversal.anchors[event.anchor] = metrics
        return metrics
    if isinstance(event, SequenceStartEvent):
        children = []
        index = 0
        while not loader.check_event(SequenceEndEvent):
            item_path = f"{path}[{index}]" if path else f"[{index}]"
            children.append(_walk_node(loader, item_path, traversal))
            index += 1
        loader.get_event()
        return _record_anchor(event.anchor, children, traversal)
    if isinstance(event, MappingStartEvent):
        children = []
        while not loader.check_event(MappingEndEvent):
            key_event = loader.peek_event()
            key_path = path
            if isinstance(key_event, ScalarEvent) and key_event.anchor is None:
                loader.get_event()
                display_key = diagnostic_value(key_event.value)
                key_path = f"{path}.{display_key}" if path else display_key
            else:
                children.append(_walk_node(loader, path, traversal))
            children.append(_walk_node(loader, key_path, traversal))
        loader.get_event()
        return _record_anchor(event.anchor, children, traversal)
    return _NodeMetrics()


def _follow_alias(
    event: AliasEvent, path: str, traversal: _Traversal
) -> _NodeMetrics:
    target = traversal.anchors[event.anchor]
    depth = target.depth + 1
    metrics = _NodeMetrics(depth=depth, expansions=target.expansions + 1)
    if depth > traversal.max_alias_depth:
        traversal.diagnostics.append(
            _limit_diagnostic(
                "alias-depth-exceeded",
                f"alias depth {depth} exceeds limit {traversal.max_alias_depth}",
                event,
                path,
                traversal.source,
            )
        )
        return metrics

    expansions = traversal.expansions + metrics.expansions
    if expansions > traversal.max_alias_expansions:
        traversal.diagnostics.append(
            _limit_diagnostic(
                "alias-expansion-exceeded",
                (
                    f"alias expansion {expansions} exceeds limit "
                    f"{traversal.max_alias_expansions}"
                ),
                event,
                path,
                traversal.source,
            )
        )
        return metrics

    traversal.expansions = expansions
    return metrics


def _record_anchor(
    anchor: str | None,
    children: list[_NodeMetrics],
    traversal: _Traversal,
) -> _NodeMetrics:
    metrics = _NodeMetrics(
        depth=max((child.depth for child in children), default=0),
        expansions=sum(child.expansions for child in children),
    )
    if anchor is not None:
        traversal.anchors[anchor] = metrics
    return metrics


def _limit_diagnostic(
    code: str,
    message: str,
    event: AliasEvent,
    path: str,
    source: str,
) -> Diagnostic:
    return Diagnostic(
        code=code,
        path=path,
        message=message,
        source=source,
        line=event.start_mark.line + 1,
        column=event.start_mark.column + 1,
    )


def _invalid_yaml_diagnostic(
    error: yaml.YAMLError, source: str
) -> Diagnostic:
    mark = getattr(error, "problem_mark", None)
    return Diagnostic(
        code="invalid-yaml",
        path="",
        message="YAML input could not be loaded safely",
        source=source,
        line=mark.line + 1 if mark is not None else 1,
        column=mark.column + 1 if mark is not None else 1,
    )
