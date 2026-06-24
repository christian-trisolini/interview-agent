"""Summarizer — turns a finished transcript into a freeform Markdown summary.

The second (and final) LLM call of a session: a different system prompt over
the stored transcript. No tools, no enforced schema.
"""
from __future__ import annotations

from app.llm.base import LLMClient
from app.prompts import SUMMARIZER_SYSTEM
from app.schemas import SessionState

_ROLE_LABEL = {"user": "OPERATORE", "assistant": "AGENTE"}


def _format_transcript(session: SessionState) -> str:
    lines = []
    for msg in session.history:
        lines.append(f"{_ROLE_LABEL.get(msg.role, msg.role)}: {msg.content}")
    return "\n\n".join(lines)


async def summarize(llm: LLMClient, session: SessionState) -> str:
    transcript = _format_transcript(session)
    user_msg = (
        f"Area: {session.area.value}. Operatore: {session.profile.name}"
        f"{', ' + session.profile.role if session.profile.role else ''}.\n\n"
        f"Trascrizione completa dell'intervista:\n\n{transcript}\n\n"
        "Produci la sintesi strutturata in Markdown."
    )
    return await llm.generate(
        SUMMARIZER_SYSTEM,
        [{"role": "user", "content": user_msg}],
        max_tokens=6000,
        effort="high",
    )
