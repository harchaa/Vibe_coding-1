"""Phase 4 — LLM recommendation engine (ranking + explanations)."""

from phases.p4_llm.llm_service import LLMService, get_llm_service
from phases.p4_llm.prompt_builder import PromptBuilder
from phases.p4_llm.provider import GroqProvider, LLMUnavailableError, OpenAIProvider
from phases.p4_llm.response_parser import ParseError, ResponseParser
from phases.p4_llm.schemas import LLMResponse, LLMResponseItem

__all__ = [
    "LLMService",
    "get_llm_service",
    "LLMUnavailableError",
    "GroqProvider",
    "OpenAIProvider",
    "PromptBuilder",
    "ParseError",
    "ResponseParser",
    "LLMResponse",
    "LLMResponseItem",
]
