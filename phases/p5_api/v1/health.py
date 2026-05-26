from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from phases.p0_foundation.config import get_settings
from phases.p1_ingestion.loader import read_ingest_metadata
from phases.p2_storage.database import db_has_restaurants_table, get_db
from phases.p2_storage.repository import RestaurantRepository

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(db: Session = Depends(get_db)) -> dict:
    """Liveness probe including database and LLM configuration status."""
    settings = get_settings()
    metadata = read_ingest_metadata()

    db_status = "not_configured"
    restaurant_count = 0

    if db_has_restaurants_table():
        repo = RestaurantRepository(db)
        restaurant_count = repo.count()
        db_status = "up" if restaurant_count > 0 else "empty"

    llm_configured = bool(settings.openai_api_key or settings.groq_api_key)
    llm_status = "configured" if llm_configured else "not_configured"

    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "phase": 5,
        "user_input_channel": "web_ui",
        "checks": {
            "api": "up",
            "database": db_status,
            "llm": llm_status,
        },
        "data": {
            "restaurant_count": restaurant_count,
            "last_ingest_at": metadata.get("ingested_at") if metadata else None,
            "last_processed_at": metadata.get("processed_at") if metadata else None,
        },
    }
