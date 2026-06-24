"""Shape of a per-area interview configuration (ported from index_1.html QB)."""
from __future__ import annotations

from pydantic import BaseModel, field_validator


class Domanda(BaseModel):
    ctx: str
    q: str


class Trigger(BaseModel):
    tipo: str
    q: str


class AreaConfig(BaseModel):
    desc: str
    attivita: list[str]
    domande: list[Domanda]
    triggers: list[Trigger]
    sistemi: list[str]
    interfacce: list[str]
    nota: str

    @field_validator("triggers")
    @classmethod
    def _five_triggers(cls, v: list[Trigger]) -> list[Trigger]:
        # The prompt builder indexes triggers[0..4]; enforce the count here so a
        # malformed area config fails loudly at import, not with an IndexError later.
        if len(v) != 5:
            raise ValueError(f"AreaConfig richiede esattamente 5 trigger, trovati {len(v)}")
        return v
