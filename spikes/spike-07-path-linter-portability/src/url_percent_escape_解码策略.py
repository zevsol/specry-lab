MAX_PATH_CODE_POINTS = 4096

_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
_MALFORMED_DETAIL = "percent-encoding 在 '%' 后必须恰好包含两个十六进制数字。"
_SEPARATOR_DETAIL = "percent-encoding 不得引入 '/' 或 '\\' 路径分隔符。"
_UTF8_DETAIL = "percent-decoded 字节不是有效 UTF-8。"


def _validate_path_bounds(path: str) -> None:
    path_length = len(path)
    if path_length == 0:
        raise ValueError("path 必须是非空 url-percent-escape-lexical 字符串。")
    if path_length > MAX_PATH_CODE_POINTS:
        raise ValueError(
            f"path 长度 {path_length} 超过本 Spike 的 "
            f"{MAX_PATH_CODE_POINTS} 个 Unicode code point 上限。"
        )


class UrlPercentEscapeRejection(ValueError):
    def __init__(self, code: str, offset: int, detail: str) -> None:
        super().__init__(detail)
        self.code = code
        self.offset = offset
        self.detail = detail


def decode_url_percent_escapes(path: str) -> str:
    _validate_path_bounds(path)
    decoded_bytes = bytearray()
    byte_origins: list[int] = []
    index = 0
    while index < len(path):
        character = path[index]
        if character == "%":
            digits = path[index + 1 : index + 3]
            if len(digits) != 2 or any(
                digit not in _HEX_DIGITS for digit in digits
            ):
                raise UrlPercentEscapeRejection(
                    "malformed_percent_encoding",
                    index,
                    _MALFORMED_DETAIL,
                )
            octet = int(digits, 16)
            if octet in (ord("/"), ord("\\")):
                raise UrlPercentEscapeRejection(
                    "encoded_separator",
                    index,
                    _SEPARATOR_DETAIL,
                )
            decoded_bytes.append(octet)
            byte_origins.append(index)
            index += 3
            continue

        encoded_character = character.encode("utf-8")
        decoded_bytes.extend(encoded_character)
        byte_origins.extend([index] * len(encoded_character))
        index += 1

    try:
        return decoded_bytes.decode("utf-8")
    except UnicodeDecodeError as error:
        raise UrlPercentEscapeRejection(
            "invalid_percent_utf8",
            byte_origins[error.start],
            _UTF8_DETAIL,
        ) from error


def _diagnostic(code: str, offset: int, detail: str) -> dict[str, str | int]:
    return {
        "code": code,
        "path": "path",
        "offset": offset,
        "message": f"path[{offset}]: {detail}",
    }


def diagnose_url_percent_escape_path(path: str) -> list[dict[str, str | int]]:
    path_length = len(path)
    if path_length == 0:
        return [
            _diagnostic(
                "empty_path",
                0,
                "path 为空，违反 url-percent-escape-lexical "
                "输入必须是非空字符串的约束。",
            )
        ]
    if path_length > MAX_PATH_CODE_POINTS:
        return [
            _diagnostic(
                "path_too_long",
                MAX_PATH_CODE_POINTS,
                f"path 包含 {path_length} 个 Unicode code point，"
                f"超过本 Spike 的 {MAX_PATH_CODE_POINTS} 上限。",
            )
        ]

    diagnostics: list[dict[str, str | int]] = []
    decoded_bytes = bytearray()
    byte_origins: list[int] = []
    index = 0
    while index < len(path):
        character = path[index]
        if character == "%":
            digits = path[index + 1 : index + 3]
            if len(digits) != 2 or any(
                digit not in _HEX_DIGITS for digit in digits
            ):
                diagnostics.append(
                    _diagnostic("malformed_percent_encoding", index, _MALFORMED_DETAIL)
                )
                index += 1
                continue
            octet = int(digits, 16)
            if octet in (ord("/"), ord("\\")):
                diagnostics.append(
                    _diagnostic("encoded_separator", index, _SEPARATOR_DETAIL)
                )
                index += 3
                continue
            decoded_bytes.append(octet)
            byte_origins.append(index)
            index += 3
            continue

        encoded_character = character.encode("utf-8")
        decoded_bytes.extend(encoded_character)
        byte_origins.extend([index] * len(encoded_character))
        index += 1

    if diagnostics:
        return sorted(
            diagnostics,
            key=lambda diagnostic: (
                diagnostic["offset"],
                diagnostic["code"],
                diagnostic["message"],
            ),
        )

    try:
        decoded_bytes.decode("utf-8")
    except UnicodeDecodeError as error:
        diagnostics.append(
            _diagnostic(
                "invalid_percent_utf8",
                byte_origins[error.start],
                _UTF8_DETAIL,
            )
        )
    return diagnostics
