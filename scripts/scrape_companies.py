"""Offline batch: enrich data/companies.json with scraped descriptions.

Reads the company registry (data/companies.json — hand-maintained list of
companies with static facts + a `website`), fetches + extracts each site, asks
the model for a structured profile, and writes it back into each record:
`description` / `source_urls` / `scraped_at` are always refreshed, and the
structured facts (sector, headquarters, founded, employees, net_worth,
products) fill any field left empty — hand-set values are kept unless
--overwrite is given. Re-run whenever a company site changes.

    python scripts/scrape_companies.py
    python scripts/scrape_companies.py --only vicat          # by id
    python scripts/scrape_companies.py --only "Vicat"        # or by name
    python scripts/scrape_companies.py --overwrite           # replace facts too

The description step uses the SCRAPER_LLM_PROVIDER model: by default a local
Ollama model (gpt-oss) — start Ollama and `ollama pull gpt-oss` first. Set
SCRAPER_LLM_PROVIDER=anthropic to use Claude instead (needs ANTHROPIC_API_KEY).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Allow `python scripts/scrape_companies.py` from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agents.company_profiler import profile_company  # noqa: E402
from app.config import settings  # noqa: E402
from app.llm.factory import build_scraper_llm  # noqa: E402
from app.scraper.fetch import ScrapeError, fetch_site  # noqa: E402
from app.store.companies import save_companies  # noqa: E402

# Structured fields the profiler can fill (description/provenance handled apart).
_STRUCTURED = ("sector", "headquarters", "founded", "employees", "net_worth", "products")


def _matches(company: dict, only: str | None) -> bool:
    if not company.get("website"):
        return False
    if only is None:
        return True
    return only in (company.get("id"), company.get("name"))


def _is_empty(value) -> bool:
    return value in (None, "", [])


async def _enrich(llm, company: dict, overwrite: bool) -> dict:
    name, website = company.get("name", company.get("id", "?")), company["website"]
    print(f"  → {name}: scraping {website}")
    result = await fetch_site(website)
    print(f"    {len(result.text)} char da {len(result.source_urls)} pagine; sintesi…")
    fields = await profile_company(llm, name, result.text)
    # Immutable update — always refresh description + provenance.
    merged = {
        **company,
        "description": fields["description"],
        "source_urls": result.source_urls,
        "scraped_at": datetime.now(timezone.utc).isoformat(),
    }
    # Structured facts: fill only blanks (preserve hand-set values), unless --overwrite.
    filled = []
    for key in _STRUCTURED:
        new = fields.get(key)
        if _is_empty(new):
            continue
        if overwrite or _is_empty(merged.get(key)):
            merged[key] = new
            filled.append(key)
    if filled:
        print(f"    campi compilati: {', '.join(filled)}")
    return merged


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", help="Scrape only this company id or name")
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite structured fields too (default: only fill empty ones)",
    )
    args = parser.parse_args()

    if settings.scraper_llm_provider.lower() == "anthropic" and not settings.anthropic_api_key:
        print("ERRORE: ANTHROPIC_API_KEY mancante (.env).", file=sys.stderr)
        return 1
    if not settings.companies_path.exists():
        print(f"ERRORE: {settings.companies_path} non trovato.", file=sys.stderr)
        return 1

    registry = json.loads(settings.companies_path.read_text(encoding="utf-8"))
    if not isinstance(registry, list):
        print("ERRORE: companies.json deve essere una lista.", file=sys.stderr)
        return 1

    llm = build_scraper_llm()
    print(f"Provider descrizioni: {settings.scraper_llm_provider}")
    updated: list[dict] = []
    done, failed = 0, []
    for company in registry:
        if not _matches(company, args.only):
            updated.append(company)
            continue
        try:
            updated.append(await _enrich(llm, company, args.overwrite))
            done += 1
        except ScrapeError as e:
            print(f"    SCRAPE FALLITO: {e}", file=sys.stderr)
            failed.append(company.get("id") or company.get("name"))
            updated.append(company)
        except Exception as e:  # noqa: BLE001 — report and keep going
            print(f"    ERRORE: {type(e).__name__}: {e}", file=sys.stderr)
            failed.append(company.get("id") or company.get("name"))
            updated.append(company)

    if done:
        save_companies(updated)
        print(f"\nAggiornate {done} descrizioni in {settings.companies_path}")
    else:
        print("Nessuna azienda aggiornata.")
    if failed:
        print(f"Fallite: {', '.join(map(str, failed))}", file=sys.stderr)
    return 0 if done else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
