"""Claude implementation of LLMClient via the official anthropic SDK."""
from __future__ import annotations

import anthropic

from app.config import settings
from app.llm.base import LLMError


class AnthropicClient:
    """Stateless wrapper around client.messages.create.

    Each call resends the full system prompt + conversation (the Messages API
    is stateless). Adaptive thinking lets the model decide how much to reason
    when choosing the next question; the system prompt is marked cacheable so
    repeated turns reuse the cached prefix where the model/prompt size allows.
    """

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self._client = anthropic.AsyncAnthropic(
            api_key=api_key or settings.anthropic_api_key
        )
        self._model = model or settings.llm_model

    async def generate(
        self,
        system: str,
        messages: list[dict],
        max_tokens: int = 1500,
        effort: str = "medium",
    ) -> str:
        try:
            resp = await self._client.messages.create(
                model=self._model,
                max_tokens=max_tokens,
                system=[
                    {
                        "type": "text",
                        "text": system,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                thinking={"type": "adaptive"},
                output_config={"effort": effort},
                messages=messages,
            )
        except anthropic.AuthenticationError as e:
            raise LLMError("Chiave API non valida o mancante.") from e
        except anthropic.APIStatusError as e:
            raise LLMError(f"Errore dal modello ({e.status_code}). Riprova.") from e
        except anthropic.APIConnectionError as e:
            raise LLMError("Impossibile contattare il modello. Controlla la rete.") from e
        except anthropic.AnthropicError as e:
            # Catch-all for anything else from the SDK (e.g. response validation
            # errors) so it surfaces as a clean LLMError, never a bare 500.
            raise LLMError(f"Errore inatteso dal provider: {type(e).__name__}.") from e

        if resp.stop_reason == "refusal":
            raise LLMError("Il modello ha rifiutato di rispondere a questa richiesta.")

        for block in resp.content:
            if block.type == "text" and block.text:
                return block.text.strip()
        raise LLMError("Il modello non ha restituito testo.")
