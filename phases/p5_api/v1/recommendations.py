import time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from phases.p0_foundation.logging_config import get_logger
from phases.p2_storage.database import get_db
from phases.p2_storage.models.schemas import RestaurantOut
from phases.p2_storage.repository import RestaurantRepository
from phases.p3_filtering.filter_service import FilterService
from phases.p3_filtering.schemas import (
    RecommendationCard,
    RecommendationMeta,
    RecommendationRequest,
    RecommendationResponse,
)
from phases.p4_llm.llm_service import LLMService, get_llm_service
from phases.p4_llm.provider import LLMUnavailableError
from phases.p4_llm.schemas import LLMResponse

router = APIRouter(tags=["recommendations"])
_log = get_logger(__name__)


# ---------------------------------------------------------------------------
# Response builders
# ---------------------------------------------------------------------------


def _fallback_explanation(restaurant: RestaurantOut) -> str:
    cuisine_str = (
        ", ".join(restaurant.cuisines[:2]) if restaurant.cuisines else "various cuisines"
    )
    area = restaurant.locality or restaurant.location or "Bengaluru"
    return f"Highly rated {cuisine_str} option in {area} within your budget."


def _build_fallback_response(
    candidates: list[RestaurantOut],
    top_k: int,
    location: str,
    elapsed_ms: int,
) -> RecommendationResponse:
    top = candidates[:top_k]
    cards = [
        RecommendationCard(
            rank=i + 1,
            name=r.name,
            cuisines=r.cuisines,
            rating=r.rating,
            estimated_cost=r.cost_for_two,
            budget_tier=r.budget_tier,
            explanation=_fallback_explanation(r),
        )
        for i, r in enumerate(top)
    ]
    count = len(top)
    summary = (
        f"Found {count} restaurant{'s' if count != 1 else ''} "
        f"matching your preferences in {location}."
    )
    return RecommendationResponse(
        summary=summary,
        recommendations=cards,
        meta=RecommendationMeta(
            candidates_considered=len(candidates),
            llm_used=False,
            latency_ms=elapsed_ms,
        ),
    )


def _build_llm_response(
    llm_result: LLMResponse,
    candidates: list[RestaurantOut],
    elapsed_ms: int,
) -> RecommendationResponse:
    candidate_map = {r.id: r for r in candidates}
    cards: list[RecommendationCard] = []
    for item in llm_result.recommendations:
        r = candidate_map.get(item.restaurant_id)
        if r is None:
            continue  # second-pass hallucination guard
        cards.append(
            RecommendationCard(
                rank=item.rank,
                name=r.name,
                cuisines=r.cuisines,
                rating=r.rating,
                estimated_cost=r.cost_for_two,
                budget_tier=r.budget_tier,
                explanation=item.explanation,
            )
        )
    return RecommendationResponse(
        summary=llm_result.summary,
        recommendations=cards,
        meta=RecommendationMeta(
            candidates_considered=len(candidates),
            llm_used=True,
            latency_ms=elapsed_ms,
        ),
    )


# ---------------------------------------------------------------------------
# Route
# ---------------------------------------------------------------------------


@router.post("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(
    body: RecommendationRequest,
    db: Session = Depends(get_db),
    llm: LLMService | None = Depends(get_llm_service),
) -> RecommendationResponse:
    """Return ranked restaurant recommendations for the given preferences.

    When an LLM API key is configured the LLM ranks candidates and provides
    natural-language explanations. On LLM failure or missing key the endpoint
    falls back to rating-sorted results with template explanations.
    """
    t_start = time.monotonic()

    _log.info(
        "recommendation_request",
        extra={
            "event": "request",
            "localities": body.localities,
            "min_cost": body.min_cost,
            "max_cost": body.max_cost,
            "cuisines": body.cuisines,
            "min_rating": body.min_rating,
            "top_k": body.top_k,
        },
    )

    # --- Filter stage ---
    t_filter = time.monotonic()
    service = FilterService(RestaurantRepository(db))
    candidates = service.get_candidates(
        localities=body.localities,
        min_cost=body.min_cost,
        max_cost=body.max_cost,
        cuisines=body.cuisines,
        min_rating=body.min_rating,
    )
    filter_ms = int((time.monotonic() - t_filter) * 1000)

    if not candidates:
        _log.info(
            "no_matches",
            extra={
                "event": "no_matches",
                "localities": body.localities,
                "filter_ms": filter_ms,
            },
        )
        raise HTTPException(
            status_code=404,
            detail={
                "code": "NO_MATCHES",
                "message": (
                    "No restaurants found matching your preferences. "
                    "Try a different location, budget, or rating threshold."
                ),
            },
        )

    # --- LLM stage (with fallback) ---
    if llm is not None and service.has_enough_for_llm(candidates):
        t_llm = time.monotonic()
        try:
            llm_result = await llm.recommend(candidates, body)
            llm_ms = int((time.monotonic() - t_llm) * 1000)
            total_ms = int((time.monotonic() - t_start) * 1000)
            _log.info(
                "recommendation_success",
                extra={
                    "event": "success",
                    "llm_used": True,
                    "candidates": len(candidates),
                    "returned": len(llm_result.recommendations),
                    "filter_ms": filter_ms,
                    "llm_ms": llm_ms,
                    "total_ms": total_ms,
                },
            )
            return _build_llm_response(llm_result, candidates, total_ms)
        except LLMUnavailableError as exc:
            llm_ms = int((time.monotonic() - t_llm) * 1000)
            _log.warning(
                "llm_unavailable_fallback",
                extra={
                    "event": "llm_fallback",
                    "error": str(exc),
                    "llm_ms": llm_ms,
                    "candidates": len(candidates),
                },
            )
            # Fall through to rating-sort fallback

    total_ms = int((time.monotonic() - t_start) * 1000)
    _log.info(
        "recommendation_success",
        extra={
            "event": "success",
            "llm_used": False,
            "candidates": len(candidates),
            "filter_ms": filter_ms,
            "total_ms": total_ms,
        },
    )
    return _build_fallback_response(candidates, body.top_k, ", ".join(body.localities), total_ms)
