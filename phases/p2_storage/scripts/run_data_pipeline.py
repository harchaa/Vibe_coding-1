#!/usr/bin/env python3
"""Run Phase 1 ingest + Phase 2 ETL/load in one command."""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from phases.p2_storage.pipeline import run_full_pipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


def main() -> None:
    raw_path, report = run_full_pipeline()
    print(f"Pipeline complete. Raw: {raw_path}")
    print(f"Valid restaurants loaded: {report.valid_rows}")


if __name__ == "__main__":
    main()
