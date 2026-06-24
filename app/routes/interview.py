"""Interview session endpoints: create, message, finish, fetch."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.deps import get_profiles, get_results, get_service, get_sessions
from app.llm.base import LLMError
from app.schemas import SessionState, err, ok
from app.services.interview import InterviewService
from app.store.profiles import ProfileStore
from app.store.results import ResultStore
from app.store.sessions import SessionStore

router = APIRouter(prefix="/api")


class CreateSessionBody(BaseModel):
    email: str


class MessageBody(BaseModel):
    text: str


def _json(status: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content=err(message).model_dump())


def _load(sessions: SessionStore, session_id: str):
    """Return (session, error_response). Exactly one is non-None."""
    try:
        session = sessions.get(session_id)
    except ValueError:
        return None, _json(400, "Identificatore sessione non valido.")
    if session is None:
        return None, _json(404, "Sessione non trovata.")
    return session, None


@router.post("/sessions")
async def create_session(
    body: CreateSessionBody,
    profiles: ProfileStore = Depends(get_profiles),
    service: InterviewService = Depends(get_service),
):
    profile = profiles.find_by_email(body.email)
    if profile is None:
        return _json(401, "Utente non riconosciuto.")
    try:
        session = await service.start_session(profile)
    except LLMError as e:
        return _json(502, str(e))
    return ok(
        {
            "session_id": session.session_id,
            "area": session.area.value,
            "register": session.profile.registro.value,
            "profile": session.profile.model_dump(),
            "opening_question": session.history[-1].content,
            "exchange_count": session.exchange_count,
            "done": session.status == "done",
        }
    )


@router.post("/sessions/{session_id}/message")
async def post_message(
    session_id: str,
    body: MessageBody,
    sessions: SessionStore = Depends(get_sessions),
    service: InterviewService = Depends(get_service),
):
    if not body.text.strip():
        return _json(400, "Messaggio vuoto.")
    session, error = _load(sessions, session_id)
    if error:
        return error
    if session.status == "done":
        return ok(
            {
                "reply": session.history[-1].content,
                "exchange_count": session.exchange_count,
                "done": True,
            }
        )
    try:
        session = await service.handle_message(session, body.text.strip())
    except LLMError as e:
        return _json(502, str(e))
    return ok(
        {
            "reply": session.history[-1].content,
            "exchange_count": session.exchange_count,
            "done": session.status == "done",
        }
    )


@router.post("/sessions/{session_id}/finish")
async def finish(
    session_id: str,
    sessions: SessionStore = Depends(get_sessions),
    results: ResultStore = Depends(get_results),
    service: InterviewService = Depends(get_service),
):
    session, error = _load(sessions, session_id)
    if error:
        return error
    if session.status == "done":
        existing = results.get(session_id)
        if existing is not None:
            # Idempotent: already finished (e.g. auto-finished at threshold).
            return ok({"summary": existing.summary, "result_id": session_id})
        # Done but the result is missing (earlier failure) — regenerate as recovery.
    try:
        result = await service.finish_session(session)
    except LLMError as e:
        return _json(502, str(e))
    return ok({"summary": result.summary, "result_id": result.session_id})


@router.get("/sessions/{session_id}")
async def get_session(
    session_id: str, sessions: SessionStore = Depends(get_sessions)
):
    session, error = _load(sessions, session_id)
    if error:
        return error
    return ok(session.model_dump())


@router.get("/sessions/{session_id}/result")
async def get_result(
    session_id: str, results: ResultStore = Depends(get_results)
):
    try:
        result = results.get(session_id)
    except ValueError:
        return _json(400, "Identificatore non valido.")
    if result is None:
        return _json(404, "Risultato non disponibile.")
    return ok(result.model_dump())
