"""Phase 3 — Preference-based filtering (independent of LLM)."""

from phases.p3_filtering.filter_service import (
    DEFAULT_TOP_K,
    MAX_CANDIDATES,
    MIN_CANDIDATES_FOR_LLM,
    FilterService,
)
from phases.p3_filtering.schemas import (
    RecommendationCard,
    RecommendationMeta,
    RecommendationRequest,
    RecommendationResponse,
)

__all__ = [
    "FilterService",
    "MAX_CANDIDATES",
    "MIN_CANDIDATES_FOR_LLM",
    "DEFAULT_TOP_K",
    "RecommendationRequest",
    "RecommendationCard",
    "RecommendationMeta",
    "RecommendationResponse",
]
