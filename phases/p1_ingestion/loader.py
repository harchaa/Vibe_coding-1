import json
import logging
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from datasets import load_dataset

from phases.p0_foundation.config import get_settings
from phases.p0_foundation.paths import DATA_METADATA_FILE, DATA_RAW_DIR

logger = logging.getLogger(__name__)


def load_hf_dataset(split: str = "train"):
    settings = get_settings()
    logger.info("Loading dataset %s split=%s", settings.hf_dataset_name, split)
    return load_dataset(settings.hf_dataset_name, split=split)


def dataset_to_rows(dataset) -> list[dict]:
    return [dict(row) for row in dataset]


def save_raw_parquet(rows: list[dict], output_dir: Path | None = None) -> Path:
    output_dir = output_dir or DATA_RAW_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    path = output_dir / f"zomato_hf_{timestamp}.parquet"
    pd.DataFrame(rows).to_parquet(path, index=False)
    logger.info("Wrote %s rows to %s", len(rows), path)
    return path


def load_raw_parquet(path: Path) -> list[dict]:
    df = pd.read_parquet(path)
    return df.to_dict(orient="records")


def latest_raw_parquet(raw_dir: Path | None = None) -> Path | None:
    raw_dir = raw_dir or DATA_RAW_DIR
    files = sorted(raw_dir.glob("zomato_hf_*.parquet"), reverse=True)
    return files[0] if files else None


def write_ingest_metadata(
    *,
    raw_path: Path,
    row_count: int,
    columns: list[str],
    source: str,
) -> None:
    metadata = {
        "source": source,
        "dataset": get_settings().hf_dataset_name,
        "ingested_at": datetime.now(UTC).isoformat(),
        "raw_path": str(raw_path),
        "row_count": row_count,
        "columns": columns,
        "field_mapping": {
            "name": "name",
            "location (city)": "extracted from address",
            "locality": "location",
            "cuisines": "cuisines",
            "rating": "rate",
            "cost_for_two": "approx_cost(for two people)",
            "address": "address",
            "url": "url",
        },
    }
    DATA_METADATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_METADATA_FILE.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    logger.info("Wrote ingest metadata to %s", DATA_METADATA_FILE)


def read_ingest_metadata() -> dict | None:
    if not DATA_METADATA_FILE.exists():
        return None
    return json.loads(DATA_METADATA_FILE.read_text(encoding="utf-8"))
