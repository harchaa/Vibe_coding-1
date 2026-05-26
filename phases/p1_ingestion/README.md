# Phase 1 — Data ingestion

- `loader.py` — Hugging Face download, raw Parquet, metadata
- `ingest.py` — orchestrates ingest
- `scripts/ingest_hf_dataset.py` — CLI entry
- `scripts/scrape_optional.py` — optional scraper stub

Output: `data/raw/zomato_hf_*.parquet`, `data/ingest_metadata.json`
