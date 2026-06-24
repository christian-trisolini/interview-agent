"""Repository for finished interview results (transcript + summary)."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from app.config import settings
from app.schemas import InterviewResult
from app.store import safe_id


class ResultStore:
    def __init__(self, directory: Optional[Path] = None) -> None:
        self._dir = directory or settings.results_dir

    def _path(self, result_id: str) -> Path:
        return self._dir / f"{safe_id(result_id)}.json"

    def get(self, result_id: str) -> Optional[InterviewResult]:
        path = self._path(result_id)
        if not path.exists():
            return None
        return InterviewResult.model_validate_json(path.read_text(encoding="utf-8"))

    def save(self, result: InterviewResult) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        # result_id == session_id
        path = self._path(result.session_id)
        # Write-then-rename so a crash mid-write can't corrupt the JSON file.
        tmp = path.parent / f"{path.name}.tmp"
        tmp.write_text(result.model_dump_json(indent=2), encoding="utf-8")
        os.replace(tmp, path)
