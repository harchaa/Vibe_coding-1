# Phase-organized project layout

Each implementation phase lives in its own folder. Shared runtime wiring is in `backend/app/main.py`.

| Folder | Phase | Contents |
|--------|-------|----------|
| [p0_foundation](./p0_foundation/) | 0 | Config, paths, env resolution |
| [p1_ingestion](./p1_ingestion/) | 1 | Hugging Face loader, ingest scripts |
| [p2_storage](./p2_storage/) | 2 | ETL, SQLite, repository, models |
| [p3_filtering](./p3_filtering/) | 3 | Filtering service *(planned)* |
| [p4_llm](./p4_llm/) | 4 | LLM engine *(planned)* |
| [p5_api](./p5_api/) | 5 | FastAPI routes (`/health`, `/meta`) |
| [p6_web_ui](./p6_web_ui/) | 6 | React web UI — **sole user input** |

## Data & config (project root)

| Path | Purpose |
|------|---------|
| `data/raw/` | Phase 1 raw Parquet |
| `data/processed/` | Phase 2 cleaned Parquet |
| `data/restaurants.db` | Phase 2 SQLite database |
| `.env` | Environment variables |

## Commands

```bash
# From project root (with backend venv active)
python phases/p2_storage/scripts/run_data_pipeline.py

# API
cd backend && uvicorn app.main:app --reload

# Web UI
cd phases/p6_web_ui && npm run dev
```

## Python imports

Packages are imported as `phases.p0_foundation`, `phases.p2_storage`, etc.  
`backend/pyproject.toml` adds the project root to `pythonpath` for tests and tooling.
