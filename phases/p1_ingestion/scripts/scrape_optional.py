#!/usr/bin/env python3
"""
Optional scraper stub (Phase 1 — not required for v1).

Supplements the Hugging Face dataset only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

RATE_LIMIT_SECONDS = 2.0
MAX_PAGES_PER_LOCATION = 50
USER_AGENT = "ZomatoRecommendationBot/0.1 (educational project)"


def main() -> None:
    print("Optional scraper is not enabled for v1.")
    print(f"Configured rate limit: {RATE_LIMIT_SECONDS}s between requests")
    print(f"Max pages per location: {MAX_PAGES_PER_LOCATION}")
    print(
        "Primary data source: Hugging Face "
        "(phases/p1_ingestion/scripts/ingest_hf_dataset.py)"
    )


if __name__ == "__main__":
    main()
