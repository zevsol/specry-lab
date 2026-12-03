_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


class UrlPercentEscapeRejection(ValueError):
    def __init__(self, code: str, offset: int, detail: str) -> None:
        super().__init__(detail)
        self.code = code
        self.offset = offset
        self.detail = detail


def decode_url_percent_escapes(path: str) -> str:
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
                    "percent-encoding 在 '%' 后必须恰好包含两个十六进制数字。",
                )
            octet = int(digits, 16)
            if octet in (ord("/"), ord("\\")):
                raise UrlPercentEscapeRejection(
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
        return decoded_bytes.decode("utf-8")
    except UnicodeDecodeError as error:
        raise UrlPercentEscapeRejection(
            "invalid_percent_utf8",
            byte_origins[error.start],
            "percent-decoded 字节不是有效 UTF-8。",
        ) from error
