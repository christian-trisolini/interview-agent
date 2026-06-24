"""Application settings, loaded from environment / .env."""
from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


class Settings(BaseSettings):
    # Absolute path so .env loads no matter the working directory (IDE run
    # configs and `python scripts/...` can launch from anywhere).
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"), env_file_encoding="utf-8", extra="ignore"
    )

    # Secrets / model
    anthropic_api_key: str = ""
    llm_model: str = "claude-opus-4-8"

    # Scraper LLM provider (offline company-description step only). The interview
    # specialists + summarizer always use Claude; the scraper can swap to a local
    # Ollama model (gpt-oss on the workstation). Values: "ollama" | "anthropic".
    scraper_llm_provider: str = "ollama"
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "gpt-oss"
    ollama_temperature: float = 0.3
    ollama_timeout: float = 120.0
    # Token floor for Ollama (num_predict). A reasoning model like gpt-oss spends
    # tokens on internal thinking before the answer, so the Anthropic-tuned
    # max_tokens can truncate it; we send max(max_tokens, this).
    ollama_num_predict: int = 4096

    # Interview behaviour
    max_exchanges: int = 25

    # Filesystem layout
    data_dir: Path = DATA_DIR
    profiles_path: Path = DATA_DIR / "profiles.json"
    companies_path: Path = DATA_DIR / "companies.json"
    sessions_dir: Path = DATA_DIR / "sessions"
    results_dir: Path = DATA_DIR / "results"
    static_dir: Path = BASE_DIR / "static"

    # Website scraper (offline batch only — scripts/scrape_companies.py)
    scrape_timeout: float = 15.0
    scrape_max_subpages: int = 4
    scrape_max_chars: int = 12000
    scrape_max_html_chars: int = 2_000_000  # cap on decoded HTML per page
    scrape_user_agent: str = "FlowLinkBot/1.0 (+process intelligence interview)"
    # Hard cap on the rendered company context before it is injected into the
    # (per-turn) specialist system prompt — bounds cost regardless of field count
    # or a profiler that ignores its word limit.
    company_context_max_chars: int = 2500
    scrape_link_keywords: list[str] = [
        "chi-siamo",
        "chi siamo",
        "about",
        "azienda",
        "company",
        "prodotti",
        "products",
        "servizi",
        "services",
        "cosa-facciamo",
        "attivita",
    ]


settings = Settings()


def ensure_data_dirs() -> None:
    """Create the runtime data directories if they do not exist."""
    settings.sessions_dir.mkdir(parents=True, exist_ok=True)
    settings.results_dir.mkdir(parents=True, exist_ok=True)
