# Phase-Wise Architecture Plan

**Project:** AI-Powered Restaurant Recommendation System (Zomato use case)  
**Related doc:** [ProblemStatement.md](../ProblemStatement.md)  
**Goal:** End-to-end blueprint from data ingestion through production deployment

> **Phase 0 status:** Implemented — see [README.md](../README.md). **User input** is via the basic web UI only.


---

## Table of Contents

1. [High-Level System Architecture](#1-high-level-system-architecture)
2. [Technology Stack (Recommended)](#2-technology-stack-recommended)
3. [Repository Structure](#3-repository-structure)
4. [Phase Overview](#4-phase-overview)
5. [Phase 0 — Foundation & Environment](#5-phase-0--foundation--environment)
6. [Phase 1 — Data Ingestion & Scraping](#6-phase-1--data-ingestion--scraping)
7. [Phase 2 — Data Processing & Storage](#7-phase-2--data-processing--storage)
8. [Phase 3 — Backend Core & Filtering](#8-phase-3--backend-core--filtering)
9. [Phase 4 — LLM Recommendation Engine](#9-phase-4--llm-recommendation-engine)
10. [Phase 5 — API Layer](#10-phase-5--api-layer)
11. [Phase 6 — Frontend Application](#11-phase-6--frontend-application)
12. [Phase 7 — Edge Cases, Testing & Observability](#12-phase-7--edge-cases-testing--observability)
13. [Phase 8 — Deployment & DevOps](#13-phase-8--deployment--devops)
14. [Cross-Cutting Concerns](#14-cross-cutting-concerns)
15. [Milestones & Definition of Done](#15-milestones--definition-of-done)

---

## 1. High-Level System Architecture

```
                                    ┌─────────────────────────────────────┐
                                    │     WEB UI (Browser) — sole input   │
                                    │  React + Vite — preference form     │
                                    │  results cards, loading, errors     │
                                    └──────────────────┬──────────────────┘
                                                       │ HTTPS
                                                       ▼
                                    ┌─────────────────────────────────────┐
                                    │         API GATEWAY / BACKEND         │
                                    │     FastAPI — REST endpoints          │
                                    │  validation, rate limit, auth (opt.)  │
                                    └───────┬─────────────────┬───────────┘
                                            │                 │
                         ┌──────────────────┘                 └──────────────────┐
                         ▼                                                        ▼
              ┌──────────────────────┐                              ┌──────────────────────┐
              │   FILTERING SERVICE   │                              │  RECOMMENDATION SVC   │
              │  location, budget,    │                              │  prompt builder       │
              │  cuisine, rating      │──────── candidates ────────▶│  LLM client           │
              └──────────┬───────────┘                              │  response parser      │
                         │                                          └──────────┬───────────┘
                         ▼                                                     │
              ┌──────────────────────┐                                         │
              │   DATA ACCESS LAYER   │                                         ▼
              │  repository / queries │                              ┌──────────────────────┐
              └──────────┬───────────┘                              │   LLM PROVIDER API    │
                         │                                          │ OpenAI / Groq / etc.  │
                         ▼                                          └──────────────────────┘
              ┌──────────────────────┐
              │   DATA STORE          │
              │ SQLite / PostgreSQL   │
              │ or Parquet + cache    │
              └──────────┬───────────┘
                         ▲
              ┌──────────┴───────────┐
              │   DATA PIPELINE      │
              │ Hugging Face load    │
              │ ETL / normalize      │
              │ optional scraper     │
              └──────────────────────┘
```

### User input model

| Role | Channel | Notes |
|------|---------|-------|
| **End user** | Basic web UI only | Preference form → `POST /api/v1/recommendations` |
| **Developers** | API docs, automated tests | Integration tests and OpenAPI; not a user-facing input path |

All production preference data originates from the React frontend. The backend does not expose a separate CLI or admin form for recommendations.

### Request flow (happy path)

1. User enters preferences in the **web UI** and submits the form.  
2. Frontend calls `POST /api/v1/recommendations` with a JSON payload derived from the form.  
3. Backend validates input and queries the data layer for matching restaurants.  
4. If candidates exist, the recommendation service builds a prompt and calls the LLM.  
5. Backend merges structured dataset fields with LLM output (rank, explanation).  
6. API returns a typed JSON response; frontend renders recommendation cards.

---

## 2. Technology Stack (Recommended)

| Layer | Primary choice | Alternatives | Rationale |
|-------|----------------|--------------|-----------|
| **Frontend (user input)** | React + Vite + TypeScript | Next.js | Sole source of end-user preferences; form + results |
| **UI** | Tailwind CSS + shadcn/ui | MUI, Chakra | Polished UI with low boilerplate |
| **Backend** | Python 3.11+ FastAPI | Flask, Node/Express | Async, OpenAPI docs, fits ML/LLM ecosystem |
| **Data loading** | `datasets` (Hugging Face) | pandas direct CSV | Matches problem dataset source |
| **Processing** | pandas, pydantic | polars | Familiar ETL for tabular data |
| **Storage** | SQLite (dev) → PostgreSQL (prod) | Parquet only | Simple start, scales for deployment |
| **LLM** | OpenAI API (gpt-4o-mini) | Groq, Anthropic, Ollama (local) | Quality + cost balance; local for offline dev |
| **Caching** | Redis (optional) | in-memory LRU | Cache identical preference queries |
| **Scraping** | httpx + BeautifulSoup (if needed) | Playwright | Only if enriching beyond HF dataset |
| **Config** | pydantic-settings + `.env` | python-dotenv | Type-safe secrets |
| **Testing** | pytest, httpx TestClient | — | API + unit coverage |
| **CI/CD** | GitHub Actions | — | Lint, test, deploy |
| **Deployment** | Docker + Railway / Render / AWS | Vercel (FE) + Render (BE) | Full-stack separation |

---

## 3. Repository Structure

Code is organized **one folder per phase** under `phases/`. The backend entrypoint wires routes together.

```
Project-Zomato/
├── phases/
│   ├── p0_foundation/          # config.py, paths.py
│   ├── p1_ingestion/           # loader.py, ingest.py, scripts/
│   ├── p2_storage/             # etl, database, repository, models/, scripts/
│   ├── p3_filtering/           # (planned) filter_service
│   ├── p4_llm/                 # (planned) llm_service, prompts/
│   ├── p5_api/v1/              # health.py, meta.py, router.py
│   └── p6_web_ui/              # React app — sole user input
├── backend/
│   ├── app/main.py             # FastAPI wiring only
│   ├── tests/
│   └── requirements.txt
├── data/                       # raw/, processed/, restaurants.db
├── docs/
└── .github/workflows/
```

See [phases/README.md](../phases/README.md) for phase commands and imports (`phases.p2_storage`, etc.).

---

## 4. Phase Overview

| Phase | Name | Duration (est.) | Deliverable |
|-------|------|-----------------|-------------|
| **0** | Foundation & environment | 1–2 days | Repo, tooling, env template |
| **1** | Data ingestion & scraping | 2–4 days | Raw + documented data sources |
| **2** | Data processing & storage | 2–3 days | Clean DB/Parquet, schema defined |
| **3** | Backend core & filtering | 2–3 days | Filter service + unit tests |
| **4** | LLM recommendation engine | 3–4 days | Ranked results with explanations |
| **5** | API layer | 2 days | REST API + OpenAPI docs |
| **6** | Frontend application | 3–5 days | Polished UI wired to API |
| **7** | Edge cases, testing, observability | 2–4 days | Hardened system, test suite |
| **8** | Deployment & DevOps | 2–3 days | Live URL, CI/CD, monitoring |

**Total estimate:** ~3–4 weeks for a solo developer; phases 5–6 can overlap partially.

---

## 5. Phase 0 — Foundation & Environment

### Objectives

- Bootstrap monorepo (or dual-repo) with consistent tooling  
- Define environment variables and secrets handling  
- Establish coding standards and CI skeleton  

### Tasks

| Task | Details |
|------|---------|
| Initialize Git | `.gitignore` for Python, Node, `.env`, `data/raw/` |
| Python virtual env | `backend/venv`, `requirements.txt` with pinned versions |
| Node project | `frontend/` with Vite + TypeScript |
| Environment template | `.env.example` with all required keys |
| Pre-commit / lint | `ruff`, `black`, `eslint`, `prettier` |
| CI skeleton | GitHub Actions: lint + test on PR |

### Environment variables

```bash
# LLM
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
LLM_MAX_TOKENS=1024
LLM_TIMEOUT_SECONDS=30

# Data
DATABASE_URL=sqlite:///./data/restaurants.db
HF_DATASET_NAME=ManikaSaini/zomato-restaurant-recommendation

# API
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:5173

# Optional
REDIS_URL=
LOG_LEVEL=INFO
```

### Exit criteria

- [x] `backend` and `frontend` run locally with placeholder health checks  
- [x] `.env.example` documented; secrets never committed  

---

## 6. Phase 1 — Data Ingestion & Scraping

### Objectives

- Load the primary Zomato dataset from Hugging Face  
- Optionally enrich or refresh data via controlled scraping (if dataset gaps exist)  
- Document data lineage and licensing  

### 6.1 Primary source — Hugging Face

| Step | Action |
|------|--------|
| 1 | Install `datasets`, `huggingface_hub` |
| 2 | Script: `scripts/ingest_hf_dataset.py` downloads dataset to `data/raw/` |
| 3 | Log row count, column names, sample rows |
| 4 | Version snapshot (date + commit hash in `data/README.md`) |

**Dataset URL:** [ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)

### 6.2 Optional scraping layer

Use scraping only to **supplement** the HF dataset—not as the sole source for v1.

| Approach | When to use | Tools |
|----------|-------------|-------|
| **Static HTML** | Public listing pages with simple structure | `httpx`, BeautifulSoup |
| **Dynamic JS pages** | SPA-heavy sites | Playwright (headless) |
| **API reverse-engineering** | If public JSON endpoints exist | `httpx` with rate limits |

**Scraper design principles:**

- Respect `robots.txt` and terms of service  
- Rate limit: e.g. 1 request / 2 seconds, exponential backoff on 429/503  
- User-Agent identification; no credential stuffing  
- Store raw HTML/JSON in `data/raw/scrape/{date}/` for reproducibility  
- Idempotent runs: dedupe by restaurant name + location hash  

**Scraper module responsibilities:**

```
scrape_optional.py
├── fetch_listing_pages(location)
├── parse_restaurant_card(html) → dict
├── normalize_to_schema(raw_dict)
└── append_to_staging_table()
```

### 6.3 Data contract (raw → staging)

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `name` | string | yes | Trim, title-case optional |
| `location` | string | yes | City or locality |
| `cuisines` | list[string] | yes | Split comma-separated values |
| `rating` | float | yes | 0.0–5.0; null → exclude or impute policy |
| `cost_for_two` | int | no | INR; derive budget tier |
| `address` | string | no | For display |
| `url` | string | no | Source link if scraped |

### Exit criteria

- [ ] HF dataset downloaded and inspectable locally  
- [ ] Scraper (if built) runs with rate limits and writes to staging  
- [ ] `data/README.md` records source, date, and field mapping  

---

## 7. Phase 2 — Data Processing & Storage

### Objectives

- Clean, normalize, and validate restaurant records  
- Persist processed data for fast filtering at query time  
- Define budget tiers and cuisine normalization  

### ETL pipeline

```
raw (HF + optional scrape)
    → validate schema (pydantic)
    → deduplicate (name + location)
    → normalize cuisines (lowercase, trim)
    → map cost → budget_tier (low / medium / high)
    → filter invalid ratings
    → write processed.parquet + load into DB
```

### Budget tier mapping (example)

| Tier | Cost for two (INR) |
|------|---------------------|
| Low | &lt; 500 |
| Medium | 500 – 1500 |
| High | &gt; 1500 |

*Adjust thresholds after exploring actual dataset distribution.*

### Storage options

| Environment | Store | Access pattern |
|-------------|-------|----------------|
| Development | SQLite file | SQLAlchemy ORM |
| Production | PostgreSQL (managed) | Connection pooling |
| Analytics / backup | Parquet in `data/processed/` | Versioned snapshots |

### Database schema (minimal)

```sql
CREATE TABLE restaurants (
    id            INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    location      TEXT NOT NULL,
    cuisines      TEXT NOT NULL,        -- JSON array or comma-separated
    rating        REAL,
    cost_for_two  INTEGER,
    budget_tier   TEXT CHECK (budget_tier IN ('low','medium','high')),
    source        TEXT DEFAULT 'huggingface',
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_location ON restaurants(location);
CREATE INDEX idx_budget ON restaurants(budget_tier);
CREATE INDEX idx_rating ON restaurants(rating);
```

### Exit criteria

- [ ] Processed dataset with &gt; 0 valid rows after cleaning  
- [ ] Repository layer can query by location, cuisine, budget, min_rating  
- [ ] Data quality report logged (dropped rows, null counts)  

---

## 8. Phase 3 — Backend Core & Filtering

### Objectives

- Implement preference-based filtering independent of the LLM  
- Return a bounded candidate set (top N by rating) for LLM input  
- Keep business logic testable without API or LLM calls  

### Filter service logic

```python
# Pseudocode
def filter_restaurants(prefs: UserPreferences) -> list[Restaurant]:
    query = base_query()
    query = query.where(location matches prefs.location)  # fuzzy or exact
    query = query.where(budget_tier == prefs.budget)
    query = query.where(rating >= prefs.min_rating)
    query = query.where(cuisines overlap prefs.cuisines)
    candidates = query.order_by(rating desc).limit(MAX_CANDIDATES)  # e.g. 20
    return candidates
```

### Configuration

| Constant | Suggested value | Purpose |
|----------|-----------------|---------|
| `MAX_CANDIDATES` | 15–25 | Limit LLM context size |
| `MIN_CANDIDATES_FOR_LLM` | 3 | Below this, skip LLM or use fallback |
| `DEFAULT_TOP_K` | 5 | Final recommendations returned |

### Location matching strategy

1. **Exact match** on normalized city name (v1)  
2. **Fuzzy match** (Phase 7): Levenshtein or alias map (`Bengaluru` → `Bangalore`)  

### Exit criteria

- [ ] Unit tests for each filter dimension  
- [ ] Filter returns expected count for known test fixtures  
- [ ] No LLM dependency in this layer  

---

## 9. Phase 4 — LLM Recommendation Engine

### Objectives

- Rank filtered candidates and generate human-readable explanations  
- Enforce structured LLM output for reliable parsing  
- Handle timeouts, retries, and cost control  

### Architecture

```
FilterService.get_candidates()
        │
        ▼
PromptBuilder.build(candidates, user_prefs)
        │
        ▼
LLMService.complete(prompt)  ──▶  Provider API
        │
        ▼
ResponseParser.parse(json)  ──▶  list[Recommendation]
        │
        ▼
Merge with dataset fields (name, rating, cost)
```

### Prompt design

**System message:** You are a restaurant recommendation assistant. Only recommend from the provided list. Output valid JSON only.

**User message structure:**

1. User preferences (location, budget, cuisines, min rating, extras)  
2. Numbered list of candidate restaurants (id, name, cuisine, rating, cost)  
3. Instructions: rank top K, explain fit, do not invent restaurants  

### Structured output schema

```json
{
  "summary": "Brief overview of options for the user",
  "recommendations": [
    {
      "restaurant_id": 42,
      "rank": 1,
      "explanation": "Matches your Italian preference and high rating in Bangalore."
    }
  ]
}
```

Use **JSON mode** or **function calling** when supported by the provider.

### LLM provider abstraction

```python
class LLMProvider(Protocol):
    async def complete(self, messages: list[dict]) -> str: ...
```

Implementations: `OpenAIProvider`, `GroqProvider`, `OllamaProvider` (local dev).

### Cost & performance controls

| Control | Implementation |
|---------|----------------|
| Token limit | Cap candidates sent; truncate long cuisine lists |
| Caching | Hash `(prefs + candidate_ids)` → cache LLM response 1h |
| Timeout | 30s; return fallback on failure |
| Retry | 2 retries with exponential backoff on 5xx |
| Model tier | `gpt-4o-mini` for prod; smaller/local for dev |

### Fallback when LLM fails

Return top K candidates sorted by rating with a template explanation:

> "Highly rated {cuisine} option in {location} within your budget."

### Exit criteria

- [ ] Prompt template versioned in `prompts/recommendation.txt`  
- [ ] Parser handles malformed JSON gracefully  
- [ ] Integration test with mocked LLM response  

---

## 10. Phase 5 — API Layer

### Objectives

- Expose a stable REST API consumed exclusively by the web UI for user-driven requests  
- Validate all inputs; return consistent error shapes  
- Auto-generate OpenAPI documentation  

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/v1/health` | Liveness + DB connectivity |
| `GET` | `/api/v1/meta/locations` | Distinct cities (for dropdown) |
| `GET` | `/api/v1/meta/cuisines` | Distinct cuisines |
| `POST` | `/api/v1/recommendations` | Main recommendation flow |

### `POST /api/v1/recommendations`

**Request body:**

```json
{
  "location": "Bangalore",
  "budget": "medium",
  "cuisines": ["Italian", "Chinese"],
  "min_rating": 4.0,
  "additional_preferences": "family-friendly, outdoor seating",
  "top_k": 5
}
```

**Response (200):**

```json
{
  "summary": "Here are five strong matches in Bangalore...",
  "recommendations": [
    {
      "rank": 1,
      "name": "Truffles",
      "cuisines": ["Italian", "Continental"],
      "rating": 4.5,
      "estimated_cost": 1200,
      "budget_tier": "medium",
      "explanation": "..."
    }
  ],
  "meta": {
    "candidates_considered": 18,
    "llm_used": true,
    "latency_ms": 2400
  }
}
```

**Error responses:**

| Status | Code | When |
|--------|------|------|
| 400 | `VALIDATION_ERROR` | Invalid budget, rating out of range |
| 404 | `NO_MATCHES` | Zero restaurants after filtering |
| 422 | `UNPROCESSABLE` | Pydantic validation failure |
| 503 | `LLM_UNAVAILABLE` | LLM down after retries (include fallback if enabled) |
| 500 | `INTERNAL_ERROR` | Unexpected server error |

### Middleware & cross-cutting

- **CORS:** Allow frontend origin only in production  
- **Request ID:** `X-Request-ID` for log correlation  
- **Rate limiting:** e.g. 30 req/min per IP (optional for demo)  
- **Timeout:** Global 60s for recommendation endpoint  

### Exit criteria

- [ ] OpenAPI docs at `/docs`  
- [ ] Contract tests for success and error paths  
- [ ] Frontend can consume API with typed client  

---

## 11. Phase 6 — Frontend Application (User Input Surface)

### Objectives

- Implement the **basic web UI** as the only end-user input channel  
- Build an intuitive preference form and results experience  
- Handle loading, empty, and error states professionally  
- Connect to backend API with type-safe client  

### Page structure

```
/  (Home)
├── Hero + short product description
├── PreferenceForm
│   ├── Location (select or autocomplete)
│   ├── Budget (radio: low / medium / high)
│   ├── Cuisine (multi-select chips)
│   ├── Min rating (slider 0–5)
│   └── Additional preferences (textarea)
├── Submit → loading skeleton
└── ResultsSection
    ├── Summary (LLM)
    └── RecommendationCard × N
```

### Component responsibilities

| Component | Responsibility |
|-----------|----------------|
| `PreferenceForm` | Controlled form, client validation, submit |
| `RecommendationCard` | Name, cuisines, rating, cost, explanation, rank badge |
| `EmptyState` | No matches — suggest relaxing filters |
| `ErrorBanner` | API errors with retry button |
| `LoadingSkeleton` | Shimmer while LLM processes |

### API client (`frontend/src/api/client.ts`)

- Base URL from `VITE_API_URL`  
- `POST /recommendations` with typed request/response  
- AbortController for cancel on unmount  
- Display `meta.latency_ms` in dev tools panel (optional)  

### UX guidelines

- Disable submit until required fields valid  
- Show “Searching…” with estimated wait hint (LLM can take 3–10s)  
- Mobile-responsive card layout  
- Accessible labels, focus states, keyboard navigation  

### State management

- **Local state:** React `useState` + `useReducer` (sufficient for v1)  
- **Server state:** TanStack Query (optional) for caching meta endpoints  

### Exit criteria

- [ ] End-to-end flow works against local backend  
- [ ] All UI states implemented (loading, empty, error, success)  
- [ ] Responsive on mobile and desktop  

---

## 12. Phase 7 — Edge Cases, Testing & Observability

### Objectives

- Harden the system against real-world failure modes  
- Achieve meaningful test coverage  
- Add logging and basic metrics for debugging  

### Edge cases matrix

| Scenario | Layer | Expected behavior |
|----------|-------|-------------------|
| No restaurants match filters | Filter | 404 `NO_MATCHES` + UI suggests broader search |
| Very few matches (1–2) | LLM | Still rank; shorter summary |
| Too many matches (&gt; 100) | Filter | Pre-limit to top 25 by rating before LLM |
| Unknown location | Filter | 404 or fuzzy suggestion list |
| Invalid cuisine spelling | Filter | Fuzzy match or ignore unknown cuisine with warning |
| LLM timeout | LLM | Fallback ranking by rating + template text |
| LLM returns invalid JSON | Parser | Retry once; then fallback |
| LLM hallucinates restaurant | Parser | Validate `restaurant_id` exists in candidate set |
| Empty `additional_preferences` | API | Treat as optional; omit from prompt |
| Duplicate restaurants in DB | ETL | Deduped at ingest; log collisions |
| Missing rating / cost in row | ETL | Exclude or default; document policy |
| Concurrent identical requests | API | Return cached response if Redis enabled |
| Huge additional_preferences text | API | Truncate to 500 chars; 400 if abusive |
| Database connection failure | API | 503 on health; graceful error on recommend |
| CORS misconfiguration | Deploy | Fix origins; clear browser error |
| API key missing / invalid | LLM | 503 with safe message; no key in response |
| Scraped data malformed | Scraper | Skip row; log warning; continue batch |

### Testing strategy

| Type | Scope | Tools |
|------|-------|-------|
| **Unit** | Filter logic, parsers, budget mapping | pytest |
| **Integration** | API + DB + mocked LLM | pytest + TestClient |
| **Contract** | Request/response JSON schema | pydantic + snapshot tests |
| **E2E** | Full user flow | Playwright (optional) |
| **Load** | 10 concurrent recommend calls | locust or k6 (optional) |

### Observability

| Signal | Implementation |
|--------|----------------|
| Structured logs | `structlog` or JSON logging with `request_id` |
| LLM metrics | Log tokens, latency, model id per request |
| Health dashboard | `/health` returns DB status + last ingest date |
| Error tracking | Sentry (optional) for production |

### Exit criteria

- [ ] Edge case matrix covered by tests or documented handlers  
- [ ] ≥ 80% coverage on filter + parser modules  
- [ ] Logs searchable by `request_id`  

---

## 13. Phase 8 — Deployment & DevOps

### Objectives

- Containerize services for reproducible deploys  
- Ship frontend and backend to production URLs  
- Secure secrets and enable HTTPS  

### Deployment topology

```
                    ┌─────────────┐
                    │   Vercel    │  ← frontend (static + CDN)
                    │  or Netlify │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │   Render    │  ← backend (Docker)
                    │  Railway    │
                    │  or AWS ECS │
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │ Postgres │ │  Redis   │ │ OpenAI   │
        │ (managed)│ │ (opt.)   │ │ API      │
        └──────────┘ └──────────┘ └──────────┘
```

### Docker setup

**`docker-compose.yml` (local prod-like):**

- `api` — FastAPI on port 8000  
- `db` — PostgreSQL 16  
- `redis` — optional cache  
- `frontend` — nginx serving built static files (or dev proxy)  

### CI/CD pipeline (GitHub Actions)

```yaml
# On pull request:
# - lint backend + frontend
# - pytest
# - build Docker images (no push)

# On merge to main:
# - run tests
# - build & push images (or platform-native deploy)
# - deploy backend → Render/Railway
# - deploy frontend → Vercel
# - run smoke test against /health
```

### Environment separation

| Env | Frontend URL | Backend URL | Database |
|-----|--------------|-------------|----------|
| Local | localhost:5173 | localhost:8000 | SQLite |
| Staging | staging.*.vercel.app | api-staging.* | Postgres (small) |
| Production | app.*.com | api.*.com | Postgres (prod) |

### Pre-deploy checklist

- [ ] `OPENAI_API_KEY` set in platform secrets (not in image)  
- [ ] `CORS_ORIGINS` includes production frontend URL  
- [ ] Database migrated / seed script run on first deploy  
- [ ] HTTPS enforced; HTTP redirects  
- [ ] Health check configured for load balancer  
- [ ] Rate limiting enabled if public  

### Post-deploy smoke tests

1. `GET /api/v1/health` → 200  
2. `GET /api/v1/meta/locations` → non-empty  
3. `POST /api/v1/recommendations` with known-good prefs → 200 + ≥ 1 result  

### Exit criteria

- [ ] Public URLs for frontend and API  
- [ ] CI green on main branch  
- [ ] README documents deploy steps and env vars  

---

## 14. Cross-Cutting Concerns

### Security

| Item | Practice |
|------|----------|
| Secrets | Never commit `.env`; use platform secret managers |
| API keys | Backend only; never expose LLM key to frontend |
| Input validation | Pydantic on all API inputs; max string lengths |
| Dependencies | Dependabot / `pip audit` / `npm audit` |
| HTTPS | Enforce in production |

### Performance targets (guidance)

| Metric | Target |
|--------|--------|
| Filter query | &lt; 100 ms |
| Full recommendation (incl. LLM) | &lt; 10 s p95 |
| Frontend TTI | &lt; 3 s on 4G |

### Documentation deliverables

- `README.md` — setup, run, deploy  
- `ARCHITECTURE.md` — this document  
- `ProblemStatement.md` — requirements  
- API docs — auto-generated OpenAPI  

---

## 15. Milestones & Definition of Done

### Milestone 1 — Data ready (end of Phase 2)

Processed restaurants in DB; filter logic verified via backend tests or dev scripts.

### Milestone 2 — Intelligence ready (end of Phase 4)

Backend returns LLM-ranked recommendations for sample payloads (tested via API; UI wiring follows in Phase 6).

### Milestone 3 — API complete (end of Phase 5)

`POST /api/v1/recommendations` stable for the web UI; contract covered by integration tests.

### Milestone 4 — Product complete (end of Phase 6)

User completes the full flow in the **web UI**: form → recommendations → cards (no Postman/curl required for normal use).

### Milestone 5 — Production ready (end of Phase 8)

Deployed app, CI/CD, edge cases handled, README complete.

### Final definition of done

- [ ] All success criteria from [ProblemStatement.md](../ProblemStatement.md) met  
- [ ] End-to-end demo via web UI: form → API → LLM → cards  
- [ ] Edge case matrix addressed  
- [ ] Live deployment with documented env setup  
- [ ] No secrets in repository  

---

*This architecture plan is the implementation roadmap for the Zomato-inspired AI restaurant recommendation project. Update phase estimates and stack choices as the team confirms constraints.*
