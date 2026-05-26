import json
import logging
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from phases.p0_foundation.paths import DATA_METADATA_FILE, DATA_PROCESSED_DIR
from phases.p1_ingestion.ingest import ingest_from_huggingface
from phases.p1_ingestion.loader import (
    latest_raw_parquet,
    load_raw_parquet,
    read_ingest_metadata,
)
from phases.p2_storage.database import get_session_factory, init_db
from phases.p2_storage.etl import run_etl
from phases.p2_storage.models.schemas import EtlReport
from phases.p2_storage.repository import RestaurantRepository

logger = logging.getLogger(__name__)


def process_raw_to_db(raw_path: Path | None = None) -> EtlReport:
    raw_path = raw_path or latest_raw_parquet()
    if raw_path is None:
        raise FileNotFoundError(
            "No raw parquet found. Run "
            "phases/p1_ingestion/scripts/ingest_hf_dataset.py first."
        )

    logger.info("Processing %s", raw_path)
    raw_rows = load_raw_parquet(raw_path)
    records, report = run_etl(raw_rows)

    processed_dir = DATA_PROCESSED_DIR
    processed_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    processed_path = processed_dir / f"restaurants_{timestamp}.parquet"

    processed_df = pd.DataFrame([r.model_dump() for r in records])
    processed_df.to_parquet(processed_path, index=False)
    logger.info("Wrote processed data to %s", processed_path)

    init_db()
    session = get_session_factory()()
    try:
        repo = RestaurantRepository(session)
        loaded = repo.replace_all(records)
        logger.info("Loaded %s restaurants into database", loaded)
    finally:
        session.close()

    metadata = read_ingest_metadata() or {}
    metadata["processed_at"] = datetime.now(UTC).isoformat()
    metadata["processed_path"] = str(processed_path)
    metadata["etl_report"] = report.model_dump()
    DATA_METADATA_FILE.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    return report


def run_full_pipeline() -> tuple[Path, EtlReport]:
    raw_path = ingest_from_huggingface()
    report = process_raw_to_db(raw_path)
    return raw_path, report
