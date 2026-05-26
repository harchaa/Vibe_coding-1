"""Phase 1 — Data ingestion from Hugging Face (optional scraper stub)."""

from phases.p1_ingestion.ingest import ingest_from_huggingface
from phases.p1_ingestion.loader import read_ingest_metadata

__all__ = ["ingest_from_huggingface", "read_ingest_metadata"]
