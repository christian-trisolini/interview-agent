"""Ollama implementation of LLMClient — a local model (e.g. gpt-oss).

Talks to Ollama's native /api/chat over HTTP (no extra SDK; httpx is already a
dependency). Used by the offline scraper so company descriptions are generated
by a model on the workstation instead of the Claude API. Stateless: the system
prompt + full messages are sent each call, matching the LLMClient contract.
"""
from __future__ import annotations

from typing import Optional

import httpx

from app.config import settings
from app.llm.base import LLMError

# gpt-oss uses the "harmony" format. When Ollama parses it, message.content is
# the final answer only; on some versions/templates the chain-of-thought leaks
# into content with channel markers. If they appear, keep only the final channel.
_FINAL_MARKER = "<|channel|>final<|message|>"
_HARMONY_TOKENS = ("<|end|>", "<|return|>", "<|start|>", "<|message|>", "<|channel|>")


def _clean_harmony(text: str) -> str:
    if _FINAL_MARKER in text:
        text = text.rsplit(_FINAL_MARKER, 1)[-1]
    for tok in _HARMONY_TOKENS:
        text = text.replace(tok, "")
    return text.strip()


class OllamaClient:
    def __init__(
        self,
        url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[float] = None,
    ) -> None:
        self._url = (url or settings.ollama_url).rstrip("/")
        self._model = model or settings.ollama_model
        self._timeout = timeout or settings.ollama_timeout

    async def generate(
        self,
        system: str,
        messages: list[dict],
        max_tokens: int = 1500,
        effort: str = "medium",
    ) -> str:
        # `effort` is accepted for interface parity but has no Ollama equivalent
        # here; gpt-oss reasons internally and Ollama returns the final answer in
        # message.content. Give the reasoning model token headroom so it isn't
        # cut off mid-thought before emitting the answer.
        payload = {
            "model": self._model,
            "messages": [{"role": "system", "content": system}, *messages],
            "stream": False,
            "options": {
                "num_predict": max(max_tokens, settings.ollama_num_predict),
                "temperature": settings.ollama_temperature,
            },
        }
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.post(f"{self._url}/api/chat", json=payload)
                resp.raise_for_status()
                data = resp.json()
        except httpx.HTTPStatusError as e:
            # Ollama returns a useful JSON error body (e.g. "model not found,
            # try pulling it first"); surface a snippet — local, no secret risk.
            detail = e.response.text[:200].strip()
            raise LLMError(
                f"Errore dal modello locale ({e.response.status_code}): {detail}"
            ) from e
        except httpx.HTTPError as e:
            raise LLMError(
                f"Impossibile contattare Ollama su {self._url}. "
                "Il server è avviato e il modello è scaricato?"
            ) from e
        except ValueError as e:  # malformed JSON body
            raise LLMError("Risposta non valida dal modello locale.") from e

        content = _clean_harmony((data.get("message") or {}).get("content", ""))
        if not content:
            raise LLMError("Il modello locale non ha restituito testo.")
        return content
