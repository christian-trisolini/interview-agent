"""Offline website scraper: fetch a company site and extract readable text.

Used only by scripts/scrape_companies.py (a manual batch job), never in the
request path. The HTTP fetch and HTML→text steps live here; turning the text
into a description is a separate LLM step (app/agents/company_profiler.py).
"""
from __future__ import annotations

from app.scraper.fetch import ScrapeError, ScrapeResult, fetch_site

__all__ = ["ScrapeError", "ScrapeResult", "fetch_site"]
