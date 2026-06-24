"""Area specialist — produces the next interview question.

This is one of the two LLM agents. It is not a process: each call rebuilds the
area system prompt and resends the full stored history (stateless API).
"""
from __future__ import annotations

from app.areas import get_area_config
from app.llm.base import LLMClient
from app.prompts import build_specialist_system_prompt
from app.schemas import SessionState


def _to_api_messages(session: SessionState) -> list[dict]:
    return [{"role": m.role, "content": m.content} for m in session.history]


async def next_question(llm: LLMClient, session: SessionState) -> str:
    config = get_area_config(session.area)
    system = build_specialist_system_prompt(
        session.area.value,
        config,
        session.profile,
        session.company_context,
    )
    return await llm.generate(
        system, _to_api_messages(session), max_tokens=2000, effort="medium"
    )
