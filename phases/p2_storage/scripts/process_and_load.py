#!/usr/bin/env python3
"""Phase 2: ETL raw parquet and load restaurants into SQLite."""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from phases.p2_storage.pipeline import process_raw_to_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


def main() -> None:
    report = process_raw_to_db()
    print("ETL report:")
    print(f"  raw_rows: {report.raw_rows}")
    print(f"  valid_rows: {report.valid_rows}")
    print(f"  dropped_rows: {report.dropped_rows}")
    print(f"  duplicates_removed: {report.duplicate_rows_removed}")
    print(f"  drop_reasons: {report.drop_reasons}")


if __name__ == "__main__":
    main()
