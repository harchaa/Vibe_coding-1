#!/usr/bin/env python3
"""Phase 1: Download Zomato dataset from Hugging Face into data/raw/."""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from phases.p1_ingestion.ingest import ingest_from_huggingface

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


def main() -> None:
    raw_path = ingest_from_huggingface()
    print(f"Ingest complete: {raw_path}")


if __name__ == "__main__":
    main()
