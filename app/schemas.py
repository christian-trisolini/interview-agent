"""Pydantic models used across the service (validated at every boundary)."""
from __future__ import annotations

from enum import Enum
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Area(str, Enum):
    AMMINISTRAZIONE = "AMMINISTRAZIONE"
    PRODUZIONE = "PRODUZIONE"
    QUALITA = "QUALITA"
    LOGISTICA = "LOGISTICA"
    ACQUISTI = "ACQUISTI"
    MANUTENZIONE = "MANUTENZIONE"


class Register(str, Enum):
    OPERATIVO = "OPERATIVO"
    TECNICO = "TECNICO"
    DIREZIONALE = "DIREZIONALE"


class Profile(BaseModel):
    """A precompiled operator profile, looked up by email at login."""

    email: str
    name: str
    area: Area
    registro: Register = Register.TECNICO
    company_id: Optional[str] = None  # → Company in data/companies.json
    role: Optional[str] = None
    notes: Optional[str] = None

    @field_validator("email")
    @classmethod
    def _normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class Company(BaseModel):
    """A company in data/companies.json, referenced by Profile.company_id.

    A hand-maintained registry of static facts (sector, size, ...). The offline
    scraper fills `description` / `source_urls` / `scraped_at`. extra="allow"
    keeps any additional fields an admin adds straight from the JSON.
    """

    model_config = ConfigDict(extra="allow")

    id: str
    name: str
    website: Optional[str] = None
    sector: Optional[str] = None
    headquarters: Optional[str] = None
    founded: Optional[str] = None
    employees: Optional[int] = None
    net_worth: Optional[str] = None
    products: Optional[str] = None
    notes: Optional[str] = None
    description: Optional[str] = None  # AI-generated from the scraped site
    source_urls: list[str] = Field(default_factory=list)
    scraped_at: Optional[str] = None


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class SessionState(BaseModel):
    session_id: str
    email: str
    profile: Profile
    area: Area
    history: list[Message] = Field(default_factory=list)
    exchange_count: int = 0
    status: Literal["active", "done"] = "active"
    created_at: str
    # Rendered company context (facts + scraped description), snapshotted at
    # session start so it stays stable for the whole interview.
    company_context: Optional[str] = None


class InterviewResult(BaseModel):
    session_id: str
    profile: Profile
    area: Area
    transcript: list[Message]
    summary: str
    exchange_count: int
    created_at: str


class ApiResponse(BaseModel):
    """Consistent envelope for every API response."""

    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None


def ok(data: Any = None) -> ApiResponse:
    return ApiResponse(success=True, data=data)


def err(message: str) -> ApiResponse:
    return ApiResponse(success=False, error=message)
