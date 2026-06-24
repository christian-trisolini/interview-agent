"""Registry mapping each functional area to its interview configuration."""
from __future__ import annotations

from app.areas.acquisti import CONFIG as ACQUISTI
from app.areas.amministrazione import CONFIG as AMMINISTRAZIONE
from app.areas.logistica import CONFIG as LOGISTICA
from app.areas.manutenzione import CONFIG as MANUTENZIONE
from app.areas.models import AreaConfig
from app.areas.produzione import CONFIG as PRODUZIONE
from app.areas.qualita import CONFIG as QUALITA
from app.schemas import Area

AREAS: dict[Area, AreaConfig] = {
    Area.AMMINISTRAZIONE: AMMINISTRAZIONE,
    Area.PRODUZIONE: PRODUZIONE,
    Area.QUALITA: QUALITA,
    Area.LOGISTICA: LOGISTICA,
    Area.ACQUISTI: ACQUISTI,
    Area.MANUTENZIONE: MANUTENZIONE,
}


def get_area_config(area: Area) -> AreaConfig:
    """Deterministic lookup — no LLM inference involved (see plan)."""
    return AREAS[area]
