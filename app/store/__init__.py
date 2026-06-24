"""File-based repositories. Swapping to a DB later touches only this package."""
from __future__ import annotations

import re

_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def safe_id(value: str) -> str:
    """Reject anything that isn't a plain id — prevents path traversal."""
    if not value or not _ID_RE.match(value):
        raise ValueError("identificatore non valido")
    return value
