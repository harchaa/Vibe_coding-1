from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from phases.p2_storage.database import get_db
from phases.p2_storage.repository import RestaurantRepository

router = APIRouter(prefix="/meta", tags=["meta"])


@router.get("/locations")
def list_locations(db: Session = Depends(get_db)) -> dict:
    repo = RestaurantRepository(db)
    return {"locations": repo.list_localities()}


@router.get("/cuisines")
def list_cuisines(db: Session = Depends(get_db)) -> dict:
    repo = RestaurantRepository(db)
    return {"cuisines": repo.list_cuisines()}


@router.get("/stats")
def data_stats(db: Session = Depends(get_db)) -> dict:
    from phases.p1_ingestion.loader import read_ingest_metadata

    repo = RestaurantRepository(db)
    metadata = read_ingest_metadata()
    return {
        "restaurant_count": repo.count(),
        "ingest_metadata": metadata,
    }
