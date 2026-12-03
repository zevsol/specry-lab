import unicodedata


def normalize_unicode_nfc(path: str) -> str:
    return unicodedata.normalize("NFC", path)
