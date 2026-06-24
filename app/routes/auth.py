"""Login: validate an email against the precompiled profiles."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.deps import get_profiles
from app.schemas import err, ok
from app.store.profiles import ProfileStore

router = APIRouter(prefix="/api")


class LoginBody(BaseModel):
    email: str


@router.post("/login")
async def login(body: LoginBody, profiles: ProfileStore = Depends(get_profiles)):
    profile = profiles.find_by_email(body.email)
    if profile is None:
        return JSONResponse(
            status_code=401, content=err("Utente non riconosciuto.").model_dump()
        )
    return ok({"profile": profile.model_dump()})
