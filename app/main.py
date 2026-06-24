"""FastAPI application: wires stores, the LLM client, the interview service,
the API routes, and the static frontend."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import ensure_data_dirs, settings
from app.llm.anthropic_client import AnthropicClient
from app.routes import auth, interview
from app.services.interview import InterviewService
from app.store.companies import CompanyStore
from app.store.profiles import ProfileStore
from app.store.results import ResultStore
from app.store.sessions import SessionStore


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fail fast on missing secret (security rule).
    if not settings.anthropic_api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY mancante. Crea un file .env (vedi .env.example)."
        )
    ensure_data_dirs()

    app.state.profiles = ProfileStore()
    app.state.sessions = SessionStore()
    app.state.results = ResultStore()
    app.state.companies = CompanyStore()
    llm = AnthropicClient()
    app.state.service = InterviewService(
        llm, app.state.sessions, app.state.results, app.state.companies
    )

    # Surface registry problems: a profile pointing at an unknown company_id, or
    # a known company with a website but no scraped description yet.
    log = logging.getLogger("interview")
    for p in app.state.profiles.all():
        if not p.company_id:
            continue
        company = app.state.companies.get(p.company_id)
        if company is None:
            log.warning(
                "Profilo %s: company_id '%s' assente in companies.json.",
                p.email,
                p.company_id,
            )
        elif company.website and not company.description:
            log.warning(
                "Azienda '%s' senza descrizione — esegui scripts/scrape_companies.py.",
                company.name,
            )
    yield


app = FastAPI(title="Interview Orchestrator", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(interview.router)

# Static frontend last, so /api/* routes take precedence over the catch-all.
app.mount("/", StaticFiles(directory=str(settings.static_dir), html=True), name="static")
