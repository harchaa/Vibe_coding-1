import pytest
from datetime import datetime
from phases.p2_storage.models.restaurant import Base
from phases.p2_storage.models.schemas import RestaurantOut, RestaurantRecord
from phases.p2_storage.repository import RestaurantRepository
from phases.p3_filtering.filter_service import (
    MAX_CANDIDATES,
    MIN_CANDIDATES_FOR_LLM,
    FilterService,
)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()


@pytest.fixture
def seeded_service(db_session):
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
            locality="Koramangala",
            cuisines=["Chinese"],
            rating=4.0,
            cost_for_two=300,
            budget_tier="low",
        ),
        RestaurantRecord(
            name="Other Locality",
            location="Bangalore",
            locality="BTM",
            cuisines=["North Indian"],
            rating=4.8,
            cost_for_two=900,
            budget_tier="medium",
        ),
        RestaurantRecord(
            name="Pasta House",
            location="Bangalore",
            locality="Koramangala",
            cuisines=["Italian", "Continental"],
            rating=4.2,
            cost_for_two=900,
            budget_tier="medium",
        ),
        RestaurantRecord(
            name="Low Rated",
            location="Bangalore",
            locality="Koramangala",
            cuisines=["Italian"],
            rating=3.0,
            cost_for_two=700,
            budget_tier="medium",
        ),
        RestaurantRecord(
            name="Expensive Place",
            location="Bangalore",
            locality="Koramangala",
            cuisines=["Fine Dining"],
            rating=4.7,
            cost_for_two=2500,
            budget_tier="high",
        ),
    ]
    repo = RestaurantRepository(db_session)
    repo.replace_all(records)
    return FilterService(repo)


def test_filter_by_locality(seeded_service) -> None:
    results = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=0, max_cost=6000, cuisines=[], min_rating=0.0
    )
    names = {r.name for r in results}
    assert "Italian Place" in names
    assert "Pasta House" in names
    assert "Other Locality" not in names  # wrong locality


def test_filter_by_cost_range(seeded_service) -> None:
    results = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=500, max_cost=1000, cuisines=[], min_rating=0.0
    )
    names = {r.name for r in results}
    assert "Italian Place" in names   # 800 — within range
    assert "Pasta House" in names     # 900 — within range
    assert "Low Rated" in names       # 700 — within range
    assert "Budget Chinese" not in names   # 300 — below min_cost
    assert "Expensive Place" not in names  # 2500 — above max_cost


def test_filter_by_cuisine(seeded_service) -> None:
    results = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=0, max_cost=6000, cuisines=["Italian"], min_rating=0.0
    )
    names = {r.name for r in results}
    assert "Italian Place" in names
    assert "Pasta House" in names  # has Italian in its cuisine list
    assert "Budget Chinese" not in names


def test_filter_by_min_rating(seeded_service) -> None:
    results = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=0, max_cost=6000, cuisines=[], min_rating=4.2
    )
    assert all(r.rating is not None and r.rating >= 4.2 for r in results)
    names = {r.name for r in results}
    assert "Low Rated" not in names


def test_results_ordered_by_rating_desc(seeded_service) -> None:
    results = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=0, max_cost=6000, cuisines=[], min_rating=0.0
    )
    ratings = [r.rating for r in results if r.rating is not None]
    assert ratings == sorted(ratings, reverse=True)


def test_empty_result_when_no_match(seeded_service) -> None:
    results = seeded_service.get_candidates(
        localities=["Narnia"], min_cost=0, max_cost=6000, cuisines=[], min_rating=0.0
    )
    assert results == []


def test_limit_respected(seeded_service) -> None:
    results = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=0, max_cost=6000, cuisines=[], min_rating=0.0, limit=2
    )
    assert len(results) <= 2


def test_has_enough_for_llm_true(seeded_service) -> None:
    results = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=0, max_cost=6000, cuisines=[], min_rating=0.0
    )
    assert FilterService.has_enough_for_llm(results) is True


def test_has_enough_for_llm_false_when_empty(seeded_service) -> None:
    assert FilterService.has_enough_for_llm([]) is False


def test_max_candidates_constant_is_reasonable() -> None:
    assert MAX_CANDIDATES >= 10
    assert MAX_CANDIDATES <= 50


def test_min_candidates_for_llm_constant() -> None:
    assert MIN_CANDIDATES_FOR_LLM >= 1
    assert MIN_CANDIDATES_FOR_LLM < MAX_CANDIDATES


def test_filter_multiple_cuisines_any_match(seeded_service) -> None:
    results = seeded_service.get_candidates(
        localities=["Koramangala"],
        min_cost=0,
        max_cost=6000,
        cuisines=["Italian", "Continental"],
        min_rating=0.0,
    )
    names = {r.name for r in results}
    assert "Italian Place" in names
    assert "Pasta House" in names  # has both Italian and Continental


def test_filter_no_cuisines_returns_all_locality_matches(seeded_service) -> None:
    no_cuisine = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=0, max_cost=6000, cuisines=[], min_rating=0.0
    )
    with_cuisine = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=0, max_cost=6000, cuisines=["Italian"], min_rating=0.0
    )
    assert len(no_cuisine) >= len(with_cuisine)


def test_filter_has_enough_for_llm_boundary() -> None:
    minimal = [
        RestaurantOut(
            id=i,
            name=f"R{i}",
            location="Bangalore",
            locality="Koramangala",
            cuisines=["Italian"],
            rating=4.0,
            cost_for_two=800,
            budget_tier="medium",
            address=None,
            url=None,
            source="test",
            created_at=datetime.now(),
        )
        for i in range(MIN_CANDIDATES_FOR_LLM)
    ]
    assert FilterService.has_enough_for_llm(minimal) is True


def test_filter_has_enough_for_llm_one_below_threshold() -> None:
    below = [
        RestaurantOut(
            id=i,
            name=f"R{i}",
            location="Bangalore",
            locality="Koramangala",
            cuisines=["Italian"],
            rating=4.0,
            cost_for_two=800,
            budget_tier="medium",
            address=None,
            url=None,
            source="test",
            created_at=datetime.now(),
        )
        for i in range(MIN_CANDIDATES_FOR_LLM - 1)
    ]
    assert FilterService.has_enough_for_llm(below) is False


def test_cost_boundary_inclusive(seeded_service) -> None:
    """min_cost and max_cost boundaries are inclusive."""
    results = seeded_service.get_candidates(
        localities=["Koramangala"], min_cost=800, max_cost=800, cuisines=[], min_rating=0.0
    )
    names = {r.name for r in results}
    assert "Italian Place" in names  # cost_for_two == 800


def test_list_localities_returns_distinct(db_session) -> None:
    repo = RestaurantRepository(db_session)
    Base.metadata.create_all(db_session.bind)
    records = [
        RestaurantRecord(
            name="A", location="Bangalore", locality="Koramangala",
            cuisines=["Italian"], rating=4.0, cost_for_two=800, budget_tier="medium",
        ),
        RestaurantRecord(
            name="B", location="Bangalore", locality="Koramangala",
            cuisines=["Chinese"], rating=4.0, cost_for_two=400, budget_tier="low",
        ),
        RestaurantRecord(
            name="C", location="Bangalore", locality="BTM",
            cuisines=["Indian"], rating=4.0, cost_for_two=600, budget_tier="medium",
        ),
    ]
    repo.replace_all(records)
    localities = repo.list_localities()
    assert localities.count("Koramangala") == 1
    assert "BTM" in localities
