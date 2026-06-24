"""Company profiler — scraped website text → structured fields + description.

Used only by scripts/scrape_companies.py (offline). One stateless LLM call per
company; returns a dict of extracted fields (sector, headquarters, founded,
employees, net_worth, products, description). Provider-agnostic: works with the
local Ollama model (gpt-oss) or Claude. The model is asked for a JSON object;
parsing is tolerant of reasoning preambles / code fences some models add.
"""
from __future__ import annotations

import json
from typing import Any

from app.llm.base import LLMClient, LLMError
from app.prompts import COMPANY_PROFILER_SYSTEM

# Keys we read back from the model (must match COMPANY_PROFILER_SYSTEM).
PROFILE_FIELDS = (
    "sector",
    "headquarters",
    "founded",
    "employees",
    "net_worth",
    "products",
    "description",
)


def _parse_json_object(text: str) -> dict:
    """Extract the first JSON object from the model output (fence/prose tolerant)."""
    t = text.strip()
    if t.startswith("```"):
        t = t.strip("`")
        if "\n" in t:
            t = t.split("\n", 1)[1]  # drop a leading ```json line
    start, end = t.find("{"), t.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise LLMError("Il modello non ha restituito un oggetto JSON.")
    try:
        # strict=False: models routinely put literal newlines inside the
        # Markdown "description" string, which strict JSON would reject.
        data = json.loads(t[start : end + 1], strict=False)
    except json.JSONDecodeError as e:
        raise LLMError(f"JSON non valido dal modello: {e}") from e
    if not isinstance(data, dict):
        raise LLMError("La risposta JSON non è un oggetto.")
    return data


def _coerce_employees(value: Any) -> int | None:
    """Company.employees is Optional[int]; salvage a number from messy values."""
    if value in (None, "", []):
        return None
    if isinstance(value, bool):  # bool is an int subclass — reject
        return None
    if isinstance(value, int):
        return value
    digits = "".join(ch for ch in str(value) if ch.isdigit())
    return int(digits) if digits else None


async def profile_company(llm: LLMClient, name: str, site_text: str) -> dict:
    user = (
        f"Azienda: {name}\n\n"
        "Testo estratto dal sito web aziendale:\n"
        f'"""\n{site_text}\n"""\n\n'
        "Produci l'oggetto JSON."
    )
    raw = await llm.generate(
        COMPANY_PROFILER_SYSTEM,
        [{"role": "user", "content": user}],
        max_tokens=2000,
        effort="high",
    )
    data = _parse_json_object(raw)
    out = {key: data.get(key) for key in PROFILE_FIELDS}
    out["employees"] = _coerce_employees(out.get("employees"))
    if not (out.get("description") or "").strip():
        raise LLMError("Il modello non ha prodotto una descrizione.")
    return out
