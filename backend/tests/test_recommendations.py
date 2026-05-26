import json

import pytest
from app.main import app
from httpx import ASGITransport, AsyncClient
from phases.p2_storage.database import get_db
from phases.p2_storage.models.restaurant import Base
from phases.p2_storage.models.schemas import RestaurantOut, RestaurantRecord
from phases.p2_storage.repository import RestaurantRepository
from phases.p3_filtering.schemas import RecommendationRequest
from phases.p4_llm.llm_service import get_llm_service
from phases.p4_llm.provider import LLMUnavailableError
from phases.p4_llm.schemas import LLMResponse, LLMResponseItem
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


@pytest.fixture
def client_with_data():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_local = sessionmaker(bind=engine)

    def override_get_db():
        session = session_local()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    session = session_local()
    RestaurantRepository(session).replace_all(
        [
            RestaurantRecord(
                name="Trattoria Roma",
                location="Bangalore",
                locality="Koramangala",
                cuisines=["Italian"],
                rating=4.5,
                cost_for_two=900,
                budget_tier="medium",
            ),
            RestaurantRecord(
                name="Canton House",
                location="Bangalore",
                locality="Koramangala",
                cuisines=["Chinese"],
                rating=4.3,
                cost_for_two=800,
                budget_tier="medium",
            ),
            RestaurantRecord(
                name="Spice Garden",
                location="Bangalore",
                locality="Koramangala",
                cuisines=["North Indian"],
                rating=4.1,
                cost_for_two=1000,
                budget_tier="medium",
            ),
        ]
    )
    session.close()

    transport = ASGITransport(app=app)
    client = AsyncClient(transport=transport, base_url="http://test")
    yield client
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_recommendations_happy_path(client_with_data) -> None:
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 4.0},
    )
    assert response.status_code == 200
    body = response.json()
    assert "recommendations" in body
    assert len(body["recommendations"]) > 0
    assert "summary" in body
    assert "meta" in body


@pytest.mark.asyncio
async def test_recommendations_card_fields(client_with_data) -> None:
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert response.status_code == 200
    card = response.json()["recommendations"][0]
    assert "rank" in card
    assert "name" in card
    assert "cuisines" in card
    assert "rating" in card
    assert "estimated_cost" in card
    assert "budget_tier" in card
    assert "explanation" in card
    assert card["rank"] == 1


@pytest.mark.asyncio
async def test_recommendations_ranked_by_rating(client_with_data) -> None:
    app.dependency_overrides[get_llm_service] = lambda: None  # force fallback — LLM reranks
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert response.status_code == 200
    ratings = [c["rating"] for c in response.json()["recommendations"]]
    assert ratings == sorted(ratings, reverse=True)


@pytest.mark.asyncio
async def test_recommendations_top_k_respected(client_with_data) -> None:
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={
            "localities": ["Koramangala"],
            "min_cost": 0,
            "max_cost": 6000,
            "min_rating": 0.0,
            "top_k": 2,
        },
    )
    assert response.status_code == 200
    assert len(response.json()["recommendations"]) <= 2


@pytest.mark.asyncio
async def test_recommendations_cuisine_filter(client_with_data) -> None:
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={
            "localities": ["Koramangala"],
            "min_cost": 0,
            "max_cost": 6000,
            "cuisines": ["Italian"],
            "min_rating": 0.0,
        },
    )
    assert response.status_code == 200
    names = {c["name"] for c in response.json()["recommendations"]}
    assert "Trattoria Roma" in names
    assert "Canton House" not in names


@pytest.mark.asyncio
async def test_recommendations_no_matches_404(client_with_data) -> None:
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={"localities": ["Narnia"], "min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert response.status_code == 404
    detail = response.json()["detail"]
    assert detail["code"] == "NO_MATCHES"


@pytest.mark.asyncio
async def test_recommendations_meta_llm_unused(client_with_data) -> None:
    """Fallback path: explicitly inject no LLM service."""
    app.dependency_overrides[get_llm_service] = lambda: None
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert response.status_code == 200
    meta = response.json()["meta"]
    assert meta["llm_used"] is False
    assert meta["candidates_considered"] >= 1
    assert meta["latency_ms"] >= 0


@pytest.mark.asyncio
async def test_recommendations_missing_locality_422(client_with_data) -> None:
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={"min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_recommendations_rating_out_of_range_422(client_with_data) -> None:
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 6.0},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_recommendations_extra_prefs_too_long_422(client_with_data) -> None:
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={
            "localities": ["Koramangala"],
            "min_cost": 0,
            "max_cost": 6000,
            "min_rating": 0.0,
            "additional_preferences": "x" * 501,
        },
    )
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# LLM path tests — inject a mock LLMService via dependency_overrides
# ---------------------------------------------------------------------------


def _llm_json(candidates_subset: list, summary: str = "LLM says great!") -> str:
    return json.dumps({
        "summary": summary,
        "recommendations": [
            {
                "restaurant_id": c["id"],
                "rank": i + 1,
                "explanation": f"LLM explanation #{i+1}.",
            }
            for i, c in enumerate(candidates_subset)
        ],
    })


class _MockLLMService:
    def __init__(self, response_json: str) -> None:
        self._response_json = response_json

    async def recommend(
        self,
        candidates: list[RestaurantOut],
        request: RecommendationRequest,
    ) -> LLMResponse:
        items = [
            LLMResponseItem(
                restaurant_id=c.id,
                rank=i + 1,
                explanation=f"LLM explanation #{i+1}.",
            )
            for i, c in enumerate(candidates[: request.top_k])
        ]
        return LLMResponse(summary="LLM says great!", recommendations=items)


class _FailingLLMService:
    async def recommend(
        self,
        candidates: list[RestaurantOut],
        request: RecommendationRequest,
    ) -> LLMResponse:
        raise LLMUnavailableError("LLM is down")


@pytest.fixture
def client_with_llm(client_with_data):
    """Re-use the DB fixture and additionally override get_llm_service."""
    mock = _MockLLMService(response_json="")
    app.dependency_overrides[get_llm_service] = lambda: mock
    yield client_with_data
    # client_with_data fixture already clears dependency_overrides on teardown


@pytest.fixture
def client_with_failing_llm(client_with_data):
    app.dependency_overrides[get_llm_service] = lambda: _FailingLLMService()
    yield client_with_data


@pytest.mark.asyncio
async def test_recommendations_llm_used_true(client_with_llm) -> None:
    response = await client_with_llm.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert response.status_code == 200
    meta = response.json()["meta"]
    assert meta["llm_used"] is True


@pytest.mark.asyncio
async def test_recommendations_llm_provides_explanation(client_with_llm) -> None:
    response = await client_with_llm.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert response.status_code == 200
    card = response.json()["recommendations"][0]
    assert "LLM explanation" in card["explanation"]


@pytest.mark.asyncio
async def test_recommendations_llm_summary_used(client_with_llm) -> None:
    response = await client_with_llm.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert response.status_code == 200
    assert response.json()["summary"] == "LLM says great!"


@pytest.mark.asyncio
async def test_recommendations_falls_back_on_llm_failure(
    client_with_failing_llm,
) -> None:
    response = await client_with_failing_llm.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert response.status_code == 200
    meta = response.json()["meta"]
    assert meta["llm_used"] is False  # graceful fallback, not a 503


@pytest.mark.asyncio
async def test_recommendations_request_id_header_present(client_with_data) -> None:
    response = await client_with_data.post(
        "/api/v1/recommendations",
        json={"localities": ["Koramangala"], "min_cost": 0, "max_cost": 6000, "min_rating": 0.0},
    )
    assert "x-request-id" in response.headers
