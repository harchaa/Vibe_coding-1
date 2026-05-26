import asyncio
from typing import Protocol, runtime_checkable


class LLMUnavailableError(Exception):
    """Raised when the LLM provider fails after all retries."""


@runtime_checkable
class LLMProvider(Protocol):
    async def complete(self, messages: list[dict]) -> str: ...


class OpenAIProvider:
    """Async OpenAI chat-completion provider with exponential-backoff retry.

    Pass `base_url` to point at any OpenAI-compatible endpoint (e.g. Groq).
    """

    _RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})
    _MAX_ATTEMPTS = 3

    def __init__(
        self,
        api_key: str,
        model: str,
        max_tokens: int,
        timeout: float,
        base_url: str | None = None,
    ) -> None:
        from openai import AsyncOpenAI

        kwargs: dict = {"api_key": api_key, "timeout": timeout}
        if base_url:
            kwargs["base_url"] = base_url
        self._client = AsyncOpenAI(**kwargs)
        self._model = model
        self._max_tokens = max_tokens

    async def complete(self, messages: list[dict]) -> str:
        import openai

        last_error: Exception | None = None
        for attempt in range(self._MAX_ATTEMPTS):
            try:
                resp = await self._client.chat.completions.create(
                    model=self._model,
                    messages=messages,  # type: ignore[arg-type]
                    response_format={"type": "json_object"},
                    max_tokens=self._max_tokens,
                )
                return resp.choices[0].message.content or ""
            except (
                openai.APITimeoutError,
                openai.APIConnectionError,
                openai.RateLimitError,
            ) as exc:
                last_error = exc
            except openai.APIStatusError as exc:
                if exc.status_code in self._RETRYABLE_STATUS:
                    last_error = exc
                else:
                    raise LLMUnavailableError(str(exc)) from exc

            if attempt < self._MAX_ATTEMPTS - 1:
                await asyncio.sleep(2**attempt)

        raise LLMUnavailableError(str(last_error)) from last_error


class GroqProvider(OpenAIProvider):
    """Groq inference via the OpenAI-compatible API."""

    _BASE_URL = "https://api.groq.com/openai/v1"

    def __init__(
        self,
        api_key: str,
        model: str,
        max_tokens: int,
        timeout: float,
    ) -> None:
        super().__init__(
            api_key=api_key,
            model=model,
            max_tokens=max_tokens,
            timeout=timeout,
            base_url=self._BASE_URL,
        )
