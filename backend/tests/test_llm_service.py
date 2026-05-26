import json
from datetime import datetime

import pytest
from phases.p2_storage.models.schemas import RestaurantOut
from phases.p3_filtering.schemas import RecommendationRequest
from phases.p4_llm.llm_service import LLMService
from phases.p4_llm.provider import LLMUnavailableError

# ---------------------------------------------------------------------------
# Helpers / stubs
# ---------------------------------------------------------------------------


def _make_candidate(id: int, name: str = "Restaurant") -> RestaurantOut:
    return RestaurantOut(
        id=id,
        name=name,
        location="Bangalore",
        locality=None,
        cuisines=["Italian"],
        rating=4.5,
        cost_for_two=800,
        budget_tier="medium",
        address=None,
        url=None,
        source="huggingface",
        created_at=datetime.now(),
    )


def _valid_response_json(candidates: list[RestaurantOut]) -> str:
    return json.dumps({
        "summary": "Great options in Bangalore!",
        "recommendations": [
            {"restaurant_id": c.id, "rank": i + 1, "explanation": f"Good pick #{i+1}."}
            for i, c in enumerate(candidates[:3])
        ],
    })


class _OkProvider:
    def __init__(self, response: str) -> None:
        self._response = response

    async def complete(self, messages: list[dict]) -> str:
        return self._response


class _FailProvider:
    async def complete(self, messages: list[dict]) -> str:
        raise LLMUnavailableError("provider down")


class _BadJsonProvider:
    async def complete(self, messages: list[dict]) -> str:
        return "not json"


CANDIDATES = [
    _make_candidate(1, "Italian Place"),
    _make_candidate(2, "Canton House"),
    _make_candidate(3, "Spice Garden"),
]

REQUEST = RecommendationRequest(
    localities=["Koramangala"],
    min_cost=500,
    max_cost=1500,
    cuisines=["Italian"],
    min_rating=4.0,
    top_k=3,
)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_recommend_returns_llm_response() -> None:
    service = LLMService(_OkProvider(_valid_response_json(CANDIDATES)))
    result = await service.recommend(CANDIDATES, REQUEST)
    assert result.summary == "Great options in Bangalore!"
    assert len(result.recommendations) == 3


@pytest.mark.asyncio
async def test_recommend_raises_on_provider_failure() -> None:
    service = LLMService(_FailProvider())
    with pytest.raises(LLMUnavailableError):
        await service.recommend(CANDIDATES, REQUEST)


@pytest.mark.asyncio
async def test_recommend_raises_after_parse_retries_exhausted() -> None:
    service = LLMService(_BadJsonProvider())
    with pytest.raises(LLMUnavailableError):
        await service.recommend(CANDIDATES, REQUEST)


@pytest.mark.asyncio
async def test_recommend_returns_cached_result_on_second_call() -> None:
    call_count = 0

    class _CountingProvider:
        async def complete(self, messages: list[dict]) -> str:
            nonlocal call_count
            call_count += 1
            return _valid_response_json(CANDIDATES)

    service = LLMService(_CountingProvider())
    await service.recommend(CANDIDATES, REQUEST)
    await service.recommend(CANDIDATES, REQUEST)
    assert call_count == 1  # second call served from cache


@pytest.mark.asyncio
async def test_recommend_respects_top_k() -> None:
    service = LLMService(_OkProvider(_valid_response_json(CANDIDATES)))
    req = RecommendationRequest(
        localities=["Koramangala"], min_cost=0, max_cost=6000, min_rating=0.0, top_k=2
    )
    result = await service.recommend(CANDIDATES, req)
    assert len(result.recommendations) <= 2


@pytest.mark.asyncio
async def test_cache_key_differs_on_different_location() -> None:
    """Different requests must not share cache entries."""
    responses: list[str] = []

    class _RecordingProvider:
        async def complete(self, messages: list[dict]) -> str:
            responses.append(messages[1]["content"])
            return _valid_response_json(CANDIDATES)

    service = LLMService(_RecordingProvider())
    req_a = RecommendationRequest(localities=["Koramangala"], min_cost=0, max_cost=1000, min_rating=0.0)
    req_b = RecommendationRequest(localities=["Indiranagar"], min_cost=0, max_cost=1000, min_rating=0.0)
    await service.recommend(CANDIDATES, req_a)
    await service.recommend(CANDIDATES, req_b)
    assert len(responses) == 2  # no cache hit across different requests
