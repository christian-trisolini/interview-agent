"""Repository over data/companies.json — the company registry.

A JSON list of company objects (hand-maintained static facts), referenced by
Profile.company_id. The offline scraper (scripts/scrape_companies.py) enriches
each with a `description`. The file is optional: if missing/corrupt every lookup
returns None and interviews still run (just without company context).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

from app.config import settings
from app.schemas import Company


class CompanyStore:
    def __init__(self, path: Optional[Path] = None) -> None:
        self._path = path or settings.companies_path
        self._by_id: dict[str, Company] = {}
        self.reload()

    def reload(self) -> None:
        if not self._path.exists():
            self._by_id = {}
            return
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            # An optional registry must never crash startup; degrade to "empty".
            self._by_id = {}
            return
        if not isinstance(raw, list):
            self._by_id = {}
            return
        by_id: dict[str, Company] = {}
        for entry in raw:
            try:
                company = Company(**entry)
            except (ValidationError, TypeError):
                continue  # skip a malformed entry, keep the rest
            by_id[company.id] = company
        self._by_id = by_id

    def get(self, company_id: Optional[str]) -> Optional[Company]:
        if not company_id:
            return None
        return self._by_id.get(company_id)

    def all(self) -> list[Company]:
        return list(self._by_id.values())


def save_companies(companies: list[dict], path: Optional[Path] = None) -> None:
    """Atomic write of the whole registry (used by the offline scraper)."""
    target = path or settings.companies_path
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.parent / f"{target.name}.tmp"
    tmp.write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, target)
