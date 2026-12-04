import logging


REDACTED = "[REDACTED]"
TRUNCATED = "...[truncated]"


class SafeLogFormatter(logging.Formatter):
    def __init__(self, tokens, max_bytes, *args, **kwargs):
        if max_bytes < 0:
            raise ValueError("max_bytes must be non-negative")
        super().__init__(*args, **kwargs)
        self._tokens = tuple(
            sorted((token for token in set(tokens) if token), key=len, reverse=True)
        )
        self._max_bytes = max_bytes

    def format(self, record):
        rendered = super().format(record)
        for token in self._tokens:
            rendered = rendered.replace(token, REDACTED)
        encoded = rendered.encode("utf-8")
        if len(encoded) <= self._max_bytes:
            return rendered

        marker = TRUNCATED.encode("utf-8")
        if self._max_bytes <= len(marker):
            return marker[: self._max_bytes].decode("utf-8")
        prefix = encoded[: self._max_bytes - len(marker)].decode(
            "utf-8", errors="ignore"
        )
        return prefix + TRUNCATED
