# Data Directory

| Path | Purpose |
|------|---------|
| `raw/` | Hugging Face exports (`zomato_hf_*.parquet`) — gitignored |
| `processed/` | Cleaned ETL output (`restaurants_*.parquet`) — gitignored |
| `restaurants.db` | SQLite database for the API (gitignored) |
| `ingest_metadata.json` | Source, timestamps, column mapping, ETL report |

## Primary source

**Dataset:** [ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)  
**Rows:** ~51,700 (Bangalore-focused)

## Field mapping (HF → app)

| App field | HF column / rule |
|-----------|------------------|
| `name` | `name` |
| `location` (city) | Extracted from `address` (e.g. Bangalore, Delhi) |
| `locality` | `location` |
| `cuisines` | `cuisines` (comma-separated → JSON list) |
| `rating` | `rate` (e.g. `4.1/5` → `4.1`) |
| `cost_for_two` | `approx_cost(for two people)` |
| `budget_tier` | Derived: low &lt; 500, medium 500–1500, high &gt; 1500 INR |
| `address` | `address` |
| `url` | `url` |

User preferences are entered via the **web UI** only. See [docs/phased-architecture.md](../docs/phased-architecture.md).

## Commands

```bash
# From project root (backend venv active)

# Phase 1 — download to data/raw/
python phases/p1_ingestion/scripts/ingest_hf_dataset.py

# Phase 2 — ETL + load SQLite
python phases/p2_storage/scripts/process_and_load.py

# Or both:
python phases/p2_storage/scripts/run_data_pipeline.py
```
