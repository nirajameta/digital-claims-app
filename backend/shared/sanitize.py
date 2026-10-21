import bleach
import re

_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def sanitize_text(value: str | None, *, max_length: int | None = None) -> str:
    if value is None:
        return ""
    cleaned = bleach.clean(str(value), tags=[], attributes={}, strip=True)
    cleaned = _CONTROL_CHARS.sub("", cleaned).strip()
    if max_length is not None:
        cleaned = cleaned[:max_length]
    return cleaned


def sanitize_email(value: str) -> str:
    return sanitize_text(value, max_length=254).lower()
