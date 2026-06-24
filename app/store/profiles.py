"""Read-only repository over the hand-maintained data/profiles.json."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from app.config import settings
from app.schemas import Profile


class ProfileStore:
    def __init__(self, path: Optional[Path] = None) -> None:
        self._path = path or settings.profiles_path
        self._by_email: dict[str, Profile] = {}
        self.reload()

    def reload(self) -> None:
        raw = json.loads(self._path.read_text(encoding="utf-8"))
        profiles = [Profile(**entry) for entry in raw]
        self._by_email = {p.email: p for p in profiles}

    def find_by_email(self, email: str) -> Optional[Profile]:
        return self._by_email.get((email or "").strip().lower())

    def all(self) -> list[Profile]:
        return list(self._by_email.values())
