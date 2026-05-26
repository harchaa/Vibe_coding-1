# Phase 2 — Data processing & storage

- `etl.py` — clean, dedupe, budget tiers
- `database.py` — SQLAlchemy engine, sessions
- `repository.py` — query/filter restaurants
- `models/` — ORM + Pydantic schemas
- `pipeline.py` — ETL + DB load
- `scripts/process_and_load.py` — ETL only
- `scripts/run_data_pipeline.py` — Phase 1 + 2

Output: `data/processed/restaurants_*.parquet`, `data/restaurants.db`
