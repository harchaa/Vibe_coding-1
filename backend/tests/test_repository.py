import pytest
from phases.p2_storage.models.restaurant import Base
from phases.p2_storage.models.schemas import RestaurantRecord
from phases.p2_storage.repository import RestaurantRepository
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()


def test_filter_by_location_budget_cuisine(db_session) -> None:
    records = [
        RestaurantRecord(
            name="Italian Place",
            location="Bangalore",
            locality="Koramangala",
            cuisines=["Italian"],
            rating=4.5,
            cost_for_two=800,
            budget_tier="medium",
        ),
        RestaurantRecord(
            name="Budget Chinese",
            location="Bangalore",
            locality="BTM",
            cuisines=["Chinese"],
            rating=4.0,
            cost_for_two=400,
            budget_tier="low",
        ),
        RestaurantRecord(
            name="Delhi Spot",
            location="Delhi",
            locality="CP",
            cuisines=["North Indian"],
            rating=4.8,
            cost_for_two=1200,
            budget_tier="medium",
        ),
    ]
    repo = RestaurantRepository(db_session)
    repo.replace_all(records)

    results = repo.filter_restaurants(
        localities=["Koramangala"],
        min_cost=0,
        max_cost=6000,
        cuisines=["Italian"],
        min_rating=4.0,
    )
    assert len(results) == 1
    assert results[0].name == "Italian Place"


def test_list_locations_and_cuisines(db_session) -> None:
    repo = RestaurantRepository(db_session)
    repo.replace_all(
        [
            RestaurantRecord(
                name="A",
                location="Bangalore",
                cuisines=["Italian", "Chinese"],
                rating=4.0,
                budget_tier="low",
                cost_for_two=300,
            ),
        ]
    )
    assert "Bangalore" in repo.list_locations()
    assert "Italian" in repo.list_cuisines()
