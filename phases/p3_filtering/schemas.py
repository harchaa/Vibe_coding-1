from pydantic import BaseModel, Field

from phases.p2_storage.models.schemas import BudgetTier

# Limits exposed to the API layer — keep in sync with filter_service constants.
DEFAULT_TOP_K = 5
MAX_TOP_K = 20

MAX_COST_CEILING = 999999  # sentinel for "no upper limit" from the frontend slider


class RecommendationRequest(BaseModel):
    localities: list[str] = Field(min_length=1, max_length=10)
    min_cost: int = Field(default=0, ge=0, le=MAX_COST_CEILING)
    max_cost: int = Field(default=MAX_COST_CEILING, ge=0, le=MAX_COST_CEILING)
    cuisines: list[str] = Field(default_factory=list)
    min_rating: float = Field(default=0.0, ge=0.0, le=5.0)
    additional_preferences: str | None = Field(default=None, max_length=500)
    top_k: int = Field(default=DEFAULT_TOP_K, ge=1, le=MAX_TOP_K)

    model_config = {"json_schema_extra": {"examples": [
        {
            "localities": ["Koramangala", "Indiranagar"],
            "min_cost": 500,
            "max_cost": 999999,
            "cuisines": ["Italian", "Chinese"],
            "min_rating": 4.0,
            "additional_preferences": "family-friendly",
            "top_k": 5,
        }
    ]}}


class RecommendationCard(BaseModel):
    rank: int
    name: str
    cuisines: list[str]
    rating: float | None
    estimated_cost: int | None
    budget_tier: BudgetTier | None
    explanation: str


class RecommendationMeta(BaseModel):
    candidates_considered: int
    llm_used: bool
    latency_ms: int


class RecommendationResponse(BaseModel):
    summary: str
    recommendations: list[RecommendationCard]
    meta: RecommendationMeta
