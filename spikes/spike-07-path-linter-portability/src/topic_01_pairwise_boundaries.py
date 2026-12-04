import unicodedata

_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


class PairBoundaryRejection(ValueError):
    def __init__(self, code: str, offset: int, detail: str) -> None:
        super().__init__(detail)
        self.code = code
        self.offset = offset
        self.detail = detail


def _canonicalize(path: str) -> str:
    decoded_bytes = bytearray()
    byte_origins: list[int] = []
    index = 0
    while index < len(path):
        character = path[index]
        if character == "%":
            digits = path[index + 1 : index + 3]
            if len(digits) != 2 or any(digit not in _HEX_DIGITS for digit in digits):
                raise PairBoundaryRejection(
                    "malformed_percent_encoding",
                    index,
                    "percent-encoding 在 '%' 后必须恰好包含两个十六进制数字。",
                )
            octet = int(digits, 16)
            if octet in (ord("/"), ord("\\")):
                raise PairBoundaryRejection(
                    "encoded_separator",
                    index,
                    "percent-encoding 不得引入 '/' 或 '\\' 路径分隔符。",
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
        decoded = decoded_bytes.decode("utf-8")
    except UnicodeDecodeError as error:
        raise PairBoundaryRejection(
            "invalid_percent_utf8",
            byte_origins[error.start],
            "percent-decoded 字节不是有效 UTF-8。",
        ) from error

    first_separator = None
    for offset, character in enumerate(decoded):
        if character not in ("/", "\\"):
            continue
        if first_separator is None:
            first_separator = character
        elif character != first_separator:
            raise PairBoundaryRejection(
                "mixed_separator",
                offset,
                "同一路径不得混用 '/' 和 '\\' 分隔符。",
            )

    return unicodedata.normalize("NFC", decoded).replace("\\", "/")


def _reject(member: str, error: PairBoundaryRejection) -> dict[str, object]:
    return {
        "decision": "reject",
        "reason": error.code,
        "left_canonical": None,
        "right_canonical": None,
        "diagnostic": {
            "member": member,
            "offset": error.offset,
            "message": f"{member}[{error.offset}]: {error.detail}",
        },
    }


def compare_path_pair(left: str, right: str) -> dict[str, object]:
    try:
        left_canonical = _canonicalize(left)
    except PairBoundaryRejection as error:
        return _reject("left", error)
    try:
        right_canonical = _canonicalize(right)
    except PairBoundaryRejection as error:
        return _reject("right", error)

    if left_canonical != right_canonical:
        return {
            "decision": "reject",
            "reason": "canonical_mismatch",
            "left_canonical": left_canonical,
            "right_canonical": right_canonical,
            "diagnostic": None,
        }
    return {
        "decision": "equivalent",
        "reason": "canonical_match",
        "left_canonical": left_canonical,
        "right_canonical": right_canonical,
        "diagnostic": None,
    }
