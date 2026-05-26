import hashlib
import json
import time

from phases.p0_foundation.config import get_settings
from phases.p2_storage.models.schemas import RestaurantOut
from phases.p3_filtering.schemas import RecommendationRequest
from phases.p4_llm.prompt_builder import PromptBuilder
from phases.p4_llm.provider import (
    GroqProvider,
    LLMProvider,
    LLMUnavailableError,
    OpenAIProvider,
)
from phases.p4_llm.response_parser import ParseError, ResponseParser
from phases.p4_llm.schemas import LLMResponse

_CACHE_TTL_SECONDS = 3600
_PARSE_RETRIES = 2  # retry once on bad JSON before giving up


class LLMService:
    """Orchestrates prompt building, provider calls, response parsing, and caching."""

    def __init__(
        self, provider: LLMProvider, cache_ttl: int = _CACHE_TTL_SECONDS
    ) -> None:
        self._provider = provider
        self._prompt_builder = PromptBuilder()
        self._parser = ResponseParser()
        self._cache_ttl = cache_ttl
        # {cache_key: (LLMResponse, expiry_monotonic)}
        self._cache: dict[str, tuple[LLMResponse, float]] = {}

    async def recommend(
        self,
        candidates: list[RestaurantOut],
        request: RecommendationRequest,
    ) -> LLMResponse:
        cache_key = self._cache_key(candidates, request)
        cached_value, cached_expiry = self._cache.get(cache_key, (None, 0.0))
        if cached_value is not None and cached_expiry > time.monotonic():
            return cached_value

        messages = self._prompt_builder.build(candidates, request)
        last_error: Exception | None = None

        for _attempt in range(_PARSE_RETRIES):
            raw = await self._provider.complete(messages)
            try:
                result = self._parser.parse(raw, candidates, request.top_k)
                self._cache[cache_key] = (result, time.monotonic() + self._cache_ttl)
                return result
            except ParseError as exc:
                last_error = exc

        raise LLMUnavailableError(
            f"LLM returned unparseable response after {_PARSE_RETRIES} attempts"
        ) from last_error

    @staticmethod
    def _cache_key(
        candidates: list[RestaurantOut],
        request: RecommendationRequest,
    ) -> str:
        payload = {
            "ids": sorted(c.id for c in candidates),
            "localities": sorted(request.localities),
            "min_cost": request.min_cost,
            "max_cost": request.max_cost,
            "cuisines": sorted(request.cuisines),
            "min_rating": request.min_rating,
            "additional_preferences": request.additional_preferences,
            "top_k": request.top_k,
        }
        return hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()


def get_llm_service() -> LLMService | None:
    """FastAPI dependency. Returns None when no LLM API key is configured."""
    settings = get_settings()
    kwargs = {
        "model": settings.llm_model,
        "max_tokens": settings.llm_max_tokens,
        "timeout": float(settings.llm_timeout_seconds),
    }
    if settings.llm_provider == "groq" and settings.groq_api_key:
        return LLMService(GroqProvider(api_key=settings.groq_api_key, **kwargs))
    if settings.openai_api_key:
        return LLMService(OpenAIProvider(api_key=settings.openai_api_key, **kwargs))
    return None
