import json

from json_canonicalization import CanonicalizationError, Diagnostic, canonicalize
from json_multiformat_roundtrip import RoundTripResult, round_trip


class RecoveryError(CanonicalizationError):
    pass


def recover_round_trip(source: bytes) -> RoundTripResult:
    text = _decode_utf8(source)
    try:
        canonical = canonicalize(text)
        document = json.loads(canonical)
        diagnostics = _link_diagnostics(document)
        if diagnostics:
            raise RecoveryError(diagnostics)
        return round_trip(canonical)
    except RecoveryError:
        raise
    except CanonicalizationError as error:
        raise RecoveryError(error.diagnostics) from None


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


def _link_diagnostics(document: object) -> list[Diagnostic]:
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
            diagnostics.append(
                Diagnostic(
                    code=f"missing-link-{field}",
                    path=path,
                    message=(
                        f"link {field} "
                        + json.dumps(reference, ensure_ascii=False)
                        + " does not match any node ID"
                    ),
                )
            )
    return diagnostics


def _mapping_path(path: str, key: str) -> str:
    return f"{path}[{json.dumps(key, ensure_ascii=False)}]"
