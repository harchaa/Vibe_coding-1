from pydantic import BaseModel


class LLMResponseItem(BaseModel):
    """Single ranked entry returned by the LLM."""

    restaurant_id: int
    rank: int
    explanation: str


class LLMResponse(BaseModel):
    """Parsed, validated LLM output ready for merging with dataset fields."""

    summary: str
    recommendations: list[LLMResponseItem]
