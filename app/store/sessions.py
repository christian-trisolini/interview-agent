"""Repository for live interview session state (one JSON file per session)."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from app.config import settings
from app.schemas import SessionState
from app.store import safe_id


class SessionStore:
    def __init__(self, directory: Optional[Path] = None) -> None:
        self._dir = directory or settings.sessions_dir

    def _path(self, session_id: str) -> Path:
        return self._dir / f"{safe_id(session_id)}.json"

    def get(self, session_id: str) -> Optional[SessionState]:
        path = self._path(session_id)
        if not path.exists():
            return None
        return SessionState.model_validate_json(path.read_text(encoding="utf-8"))

    def save(self, session: SessionState) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        path = self._path(session.session_id)
        # Write-then-rename so a crash mid-write can't corrupt the JSON file.
        tmp = path.parent / f"{path.name}.tmp"
        tmp.write_text(session.model_dump_json(indent=2), encoding="utf-8")
        os.replace(tmp, path)
