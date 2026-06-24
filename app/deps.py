"""FastAPI dependency providers — read components built at startup."""
from __future__ import annotations

from fastapi import Request

from app.services.interview import InterviewService
from app.store.companies import CompanyStore
from app.store.profiles import ProfileStore
from app.store.results import ResultStore
from app.store.sessions import SessionStore


def get_profiles(request: Request) -> ProfileStore:
    return request.app.state.profiles


def get_companies(request: Request) -> CompanyStore:
    return request.app.state.companies


def get_sessions(request: Request) -> SessionStore:
    return request.app.state.sessions


def get_results(request: Request) -> ResultStore:
    return request.app.state.results


def get_service(request: Request) -> InterviewService:
    return request.app.state.service
