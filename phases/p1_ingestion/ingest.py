import logging
from pathlib import Path

from phases.p1_ingestion.loader import (
    dataset_to_rows,
    load_hf_dataset,
    save_raw_parquet,
    write_ingest_metadata,
)

logger = logging.getLogger(__name__)


def ingest_from_huggingface() -> Path:
    """Download HF dataset and write raw Parquet + metadata."""
    dataset = load_hf_dataset()
    rows = dataset_to_rows(dataset)
    raw_path = save_raw_parquet(rows)
    write_ingest_metadata(
        raw_path=raw_path,
        row_count=len(rows),
        columns=list(dataset.column_names),
        source="huggingface",
    )
    logger.info("Ingest complete: %s", raw_path)
    return raw_path
