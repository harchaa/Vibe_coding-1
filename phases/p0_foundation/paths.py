from pathlib import Path

# phases/p0_foundation/paths.py → project root is two levels up
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"
DATA_METADATA_FILE = DATA_DIR / "ingest_metadata.json"

DEFAULT_DB_PATH = DATA_DIR / "restaurants.db"
