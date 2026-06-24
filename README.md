# Interview Orchestrator

AI interviewer for Italian manufacturing SMEs. An operator logs in with their
email; the email maps to a precompiled profile that fixes the **functional
area**; the matching **area specialist** runs an adaptive interview; at the end
the system stores the **full transcript + an AI-generated summary**.

Successor to the `index_1.html` browser prototype — the API key now lives
server-side, setup is driven by an email→profile lookup, and the 6 area
question banks are served by dedicated specialists.

## How it works (no orchestrator agent)

Picking the specialist is a **deterministic dict lookup** (`AREAS[profile.area]`),
not LLM inference — the email already determines the area. There are exactly
two LLM agents:

- **Area specialist** (one of 6) — asks the next question each turn.
- **Summarizer** — produces the final summary.

The Claude Messages API is **stateless**: there is no server-side chat or agent
instance. Each turn resends the area system prompt + the full conversation
(stored in `data/sessions/<id>.json`); the model re-reads the transcript and
returns the next question.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate   # .venv already present
pip install -r requirements.txt
cp .env.example .env          # then edit .env and set ANTHROPIC_API_KEY
```

`.env`:

```
ANTHROPIC_API_KEY=sk-ant-...
LLM_MODEL=claude-opus-4-8     # or claude-sonnet-4-6 for lower cost
MAX_EXCHANGES=25
```

## Run

```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000 and log in with a seeded email from
`data/profiles.json`, e.g. `mario.rossi@example.com` (PRODUZIONE) or
`christian.trisolini@supsi.ch` (ACQUISTI).

## Profiles

`data/profiles.json` is hand-maintained — one object per operator:

```json
{ "email": "...", "name": "...", "area": "PRODUZIONE",
  "registro": "TECNICO", "company_id": "vicat", "role": "...", "notes": "..." }
```

`area` ∈ AMMINISTRAZIONE · PRODUZIONE · QUALITA · LOGISTICA · ACQUISTI · MANUTENZIONE
`registro` ∈ OPERATIVO · TECNICO · DIREZIONALE (sets the interview tone)
`company_id` — optional; references a company in `data/companies.json` (below).

## Companies (`data/companies.json`)

The company registry is a hand-maintained JSON **list** of companies; profiles
link to one via `company_id`. Each record holds static facts plus a `website`
and a scraper-filled `description`:

```json
{ "id": "vicat", "name": "Vicat", "website": "https://www.vicat.com/",
  "sector": "...", "headquarters": "...", "founded": "1853",
  "employees": null, "net_worth": null, "products": null, "notes": "...",
  "description": null, "source_urls": [], "scraped_at": null }
```

`id` + `name` are required; everything else is optional and **any extra field
you add is kept and shown to the specialist** (the schema allows extras). At
session start the whole record (facts + description) is rendered into a `PROFILO
AZIENDA` block injected into the specialist's system prompt.

### Filling `description` (website scraper)

```bash
python scripts/scrape_companies.py              # every company with a website
python scripts/scrape_companies.py --only vicat # by id, or --only "Vicat" by name
```

It fetches each homepage + a few key pages (httpx + BeautifulSoup) and asks the
configured model for a structured JSON profile. `description` (Settore /
Prodotti·Servizi / Dimensione·Mercati / Processi produttivi), `source_urls` and
`scraped_at` are always refreshed; the structured facts (`sector`,
`headquarters`, `founded`, `employees`, `net_worth`, `products`) **fill any
field you left empty** — values you set by hand are kept unless you pass
`--overwrite`.

The description model is set by `SCRAPER_LLM_PROVIDER`:

- `ollama` (default) — a **local model** (e.g. `gpt-oss`) via Ollama's
  `/api/chat`. Start Ollama and `ollama pull gpt-oss` first; point `OLLAMA_URL`
  at your workstation/host and set `OLLAMA_MODEL`. No API key needed. The
  interview itself still uses Claude — only this offline step is local.
- `anthropic` — reuse the Claude API (`ANTHROPIC_API_KEY`).

The server reads `companies.json` **once at startup**, so
**restart it** after re-scraping; it logs a warning for any profile whose
`company_id` is unknown or whose company has a `website` but no description yet.
The registry is **optional**: a missing/corrupt file just means interviews run
without company context.

## API

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/login` | validate email → profile |
| POST | `/api/sessions` | start an interview (returns opening question) |
| POST | `/api/sessions/{id}/message` | send an answer, get the next question |
| POST | `/api/sessions/{id}/finish` | end + generate the summary |
| GET | `/api/sessions/{id}` | session state (resume) |
| GET | `/api/sessions/{id}/result` | transcript + summary |

All responses use the envelope `{ success, data, error }`.

## Data layout

- `data/profiles.json` — committed, hand-maintained (operators → `company_id`).
- `data/companies.json` — committed company registry; `description` enriched by
  `scripts/scrape_companies.py`.
- `data/sessions/<id>.json` — live session state (gitignored).
- `data/results/<id>.json` — transcript + summary (gitignored).

## Notes / limits

- Login is **email-only** (no password) — fine for a controlled internal tool,
  not production-grade auth.
- Storage is file/JSON only (no database). The `store/` repositories isolate
  this so a DB can be swapped in later.
- The LLM provider sits behind `app/llm/base.py`; only the Anthropic client
  ships now. A local/OpenAI-compatible client can be added without touching the
  agents.
