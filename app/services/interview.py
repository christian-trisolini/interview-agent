"""Interview lifecycle coordinator — plain code, NOT an agent.

Routing is a deterministic `profile.area` → specialist lookup (the email
already fixed the area), so there is no orchestrator LLM. This class owns the
session loop: start, per-turn, completion, and finish→summarize.
State is updated immutably (model_copy), never mutated in place.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from app.agents import specialist, summarizer
from app.config import settings
from app.llm.base import LLMClient
from app.prompts import format_company_context
from app.schemas import Company, InterviewResult, Message, Profile, SessionState
from app.store.companies import CompanyStore
from app.store.results import ResultStore
from app.store.sessions import SessionStore


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class InterviewService:
    def __init__(
        self,
        llm: LLMClient,
        sessions: SessionStore,
        results: ResultStore,
        companies: CompanyStore,
        max_exchanges: Optional[int] = None,
    ) -> None:
        self._llm = llm
        self._sessions = sessions
        self._results = results
        self._companies = companies
        self._max = max_exchanges or settings.max_exchanges

    # ---- lifecycle -------------------------------------------------------

    async def start_session(self, profile: Profile) -> SessionState:
        company = self._companies.get(profile.company_id)
        context = format_company_context(company) if company else None
        session = SessionState(
            session_id=uuid.uuid4().hex,
            email=profile.email,
            profile=profile,
            area=profile.area,
            history=[Message(role="user", content=self._init_message(profile, company))],
            exchange_count=0,
            status="active",
            created_at=_now(),
            company_context=context,
        )
        opening = await specialist.next_question(self._llm, session)
        session = self._append(session, "assistant", opening)
        self._sessions.save(session)
        return session

    async def handle_message(self, session: SessionState, text: str) -> SessionState:
        if session.status == "done":
            return session
        session = self._append(session, "user", text)
        session = session.model_copy(update={"exchange_count": session.exchange_count + 1})
        reply = await specialist.next_question(self._llm, session)
        session = self._append(session, "assistant", reply)
        self._sessions.save(session)

        if session.exchange_count >= self._max:
            await self.finish_session(session)
            session = session.model_copy(update={"status": "done"})
        return session

    async def finish_session(self, session: SessionState) -> InterviewResult:
        summary = await summarizer.summarize(self._llm, session)
        done = session.model_copy(update={"status": "done"})
        self._sessions.save(done)
        result = InterviewResult(
            session_id=session.session_id,
            profile=session.profile,
            area=session.area,
            transcript=session.history,
            summary=summary,
            exchange_count=session.exchange_count,
            created_at=_now(),
        )
        self._results.save(result)
        return result

    # ---- helpers ---------------------------------------------------------

    @staticmethod
    def _append(session: SessionState, role: str, content: str) -> SessionState:
        return session.model_copy(
            update={"history": [*session.history, Message(role=role, content=content)]}
        )

    @staticmethod
    def _init_message(profile: Profile, company: Optional[Company]) -> str:
        parts = [f"Operatore: {profile.name}"]
        if profile.role:
            parts.append(f"ruolo: {profile.role}")
        if company:
            parts.append(f"azienda: {company.name}")
        meta = ", ".join(parts)
        return (
            f"{meta}. Area: {profile.area.value}, "
            f"registro: {profile.registro.value}. Avvia l'intervista."
        )
