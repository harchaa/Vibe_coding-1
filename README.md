# Zomato AI Restaurant Recommendations

AI-powered restaurant recommendation system (Zomato-inspired). Combines structured restaurant data with an LLM for personalized suggestions.

**User input:** Preferences are entered only through the **basic web UI** (`phases/p6_web_ui/`). The React app submits them to the FastAPI backend; users do not interact via CLI or raw API calls.

| Doc | Description |
|-----|-------------|
| [ProblemStatement.md](./ProblemStatement.md) | Requirements and success criteria |
| [docs/phased-architecture.md](./docs/phased-architecture.md) | Phase-wise implementation plan |
| [EDGE_CASES.md](./EDGE_CASES.md) | Edge case catalog for QA |

## Current status

| Phase | Status | Highlights |
|-------|--------|------------|
| **0** | Done | FastAPI + React scaffold, CI, env template |
| **1** | Done | HF ingest → `data/raw/*.parquet`, metadata |
| **2** | Done | ETL, SQLite DB, repository filters, meta API |
| **3+** | Planned | LLM recommendations, web UI form |

### Data pipeline (Phases 1–2)

```bash
cd backend && source venv/bin/activate
pip install -r requirements.txt

# From project root — full ingest + ETL + DB load
python phases/p2_storage/scripts/run_data_pipeline.py

# Or step by step:
python phases/p1_ingestion/scripts/ingest_hf_dataset.py
python phases/p2_storage/scripts/process_and_load.py
```

**API after data load:**

- `GET /api/v1/health` — includes `restaurant_count`
- `GET /api/v1/meta/locations` — cities for the UI dropdown
- `GET /api/v1/meta/cuisines` — cuisine list
- `GET /api/v1/meta/stats` — ingest metadata + counts

## Prerequisites

- Python 3.11+
- Node.js 20+

## Quick start

### 1. Environment

```bash
cp .env.example .env
# Optional: set OPENAI_API_KEY when implementing LLM (Phase 4)
```

### 2. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API: http://localhost:8000  
- Docs: http://localhost:8000/docs  
- Health: http://localhost:8000/api/v1/health  

### 3. Web UI (Phase 6)

```bash
cd phases/p6_web_ui
cp .env.example .env
npm install
npm run dev
```

- App: http://localhost:5173  

### 4. Tests & lint

```bash
# Backend
cd backend && source venv/bin/activate
pytest -v
ruff check app tests
black --check app tests

# Web UI
cd phases/p6_web_ui
npm run lint
npm run build
```

## Project structure

```
Project-Zomato/
├── phases/
│   ├── p0_foundation/   # Config & paths
│   ├── p1_ingestion/    # Hugging Face ingest
│   ├── p2_storage/      # ETL, DB, repository
│   ├── p3_filtering/    # (planned)
│   ├── p4_llm/          # (planned)
│   ├── p5_api/          # REST routes
│   └── p6_web_ui/       # React UI — user input
├── backend/             # App entry (main.py) + tests
├── data/                # Raw, processed, SQLite
├── docs/                # Architecture docs
└── .github/workflows    # CI
```

See [phases/README.md](./phases/README.md) for details.

## Next phase

**Phase 3 — Filtering service:** Wire repository filters into `POST /api/v1/recommendations` (LLM ranking in Phase 4).
