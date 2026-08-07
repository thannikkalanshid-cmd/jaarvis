"""Provider-agnostic LLM clients and resilient AI service."""

import asyncio
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal, Protocol, Sequence

import httpx
import openai
from openai import AsyncOpenAI

from core.config import Settings


logger = logging.getLogger(__name__)


class BrainError(Exception):
    """Base exception for AI brain failures."""


class MissingConfigurationError(BrainError):
    """Raised when the selected provider lacks required configuration."""


class ProviderAuthenticationError(BrainError):
    """Raised when an LLM provider rejects credentials."""


class ProviderNetworkError(BrainError):
    """Raised when an LLM provider cannot be reached."""


class ProviderTimeoutError(BrainError):
    """Raised when an LLM provider exceeds its configured timeout."""


class ModelUnavailableError(BrainError):
    """Raised when the configured model is unavailable."""


class LLMResponseError(BrainError):
    """Raised when a provider returns an invalid or empty response."""


@dataclass(frozen=True, slots=True)
class ChatMessage:
    """A provider-neutral chat message."""

    role: Literal["system", "user", "assistant"]
    content: str


class LLMProvider(ABC):
    """Contract implemented by all chat-completion providers."""

    @abstractmethod
    async def generate(self, messages: Sequence[ChatMessage]) -> str:
        """Return one assistant response for the supplied conversation."""


class MemoryQuestionResolver(Protocol):
    """Optional dependency that can answer a user question from local memory."""

    def resolve_memory_question(self, user_text: str) -> str | None:
        """Return a local-memory response, or ``None`` when an LLM is needed."""


class OpenAIProvider(LLMProvider):
    """OpenAI implementation of the common LLM provider contract."""

    def __init__(self, settings: Settings) -> None:
        if settings.openai_api_key is None:
            raise MissingConfigurationError(
                "OPENAI_API_KEY is required when AI_PROVIDER=openai."
            )
        self._model_name = settings.model_name
        self._temperature = settings.temperature
        self._client = AsyncOpenAI(
            api_key=settings.openai_api_key.get_secret_value(),
            timeout=settings.ai_timeout_seconds,
            max_retries=0,
        )

    async def generate(self, messages: Sequence[ChatMessage]) -> str:
        try:
            response = await self._client.chat.completions.create(
                model=self._model_name,
                messages=[{"role": item.role, "content": item.content} for item in messages],
                temperature=self._temperature,
            )
        except openai.AuthenticationError as error:
            raise ProviderAuthenticationError("OpenAI rejected the configured API key.") from error
        except openai.APITimeoutError as error:
            raise ProviderTimeoutError("OpenAI request timed out.") from error
        except openai.APIConnectionError as error:
            raise ProviderNetworkError("Unable to reach OpenAI.") from error
        except openai.NotFoundError as error:
            raise ModelUnavailableError("The configured OpenAI model is unavailable.") from error
        except openai.APIStatusError as error:
            raise BrainError("OpenAI returned an API error.") from error

        content = response.choices[0].message.content if response.choices else None
        if not content or not content.strip():
            raise LLMResponseError("OpenAI returned an empty response.")
        return content.strip()


class OllamaProvider(LLMProvider):
    """Ollama HTTP implementation of the common LLM provider contract."""

    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.ollama_url.rstrip("/")
        self._model_name = settings.model_name
        self._temperature = settings.temperature
        self._timeout = settings.ai_timeout_seconds

    async def generate(self, messages: Sequence[ChatMessage]) -> str:
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._base_url}/api/chat",
                    json={
                        "model": self._model_name,
                        "messages": [
                            {"role": item.role, "content": item.content}
                            for item in messages
                        ],
                        "stream": False,
                        "options": {"temperature": self._temperature},
                    },
                )
                response.raise_for_status()
        except httpx.TimeoutException as error:
            raise ProviderTimeoutError("Ollama request timed out.") from error
        except httpx.ConnectError as error:
            raise ProviderNetworkError("Unable to reach Ollama.") from error
        except httpx.HTTPStatusError as error:
            if error.response.status_code == 404:
                raise ModelUnavailableError("The configured Ollama model is unavailable.") from error
            raise BrainError("Ollama returned an HTTP error.") from error

        content = response.json().get("message", {}).get("content")
        if not isinstance(content, str) or not content.strip():
            raise LLMResponseError("Ollama returned an empty or invalid response.")
        return content.strip()


def create_llm_provider(settings: Settings) -> LLMProvider:
    """Build the configured provider without leaking provider details upward."""
    if settings.ai_provider == "openai":
        return OpenAIProvider(settings)
    return OllamaProvider(settings)


class AIService:
    """Retries provider calls and exposes a simple prompt-to-response operation."""

    def __init__(
        self,
        provider: LLMProvider,
        system_prompt: str,
        max_retries: int = 2,
        retry_delay_seconds: float = 1.0,
        memory_resolver: MemoryQuestionResolver | None = None,
    ) -> None:
        self._provider = provider
        self._system_prompt = system_prompt
        self._max_retries = max_retries
        self._retry_delay_seconds = retry_delay_seconds
        self._memory_resolver = memory_resolver

    async def respond(self, user_text: str) -> str:
        """Send user text with the system prompt and return the assistant response."""
        normalized_text = user_text.strip()
        if not normalized_text:
            raise ValueError("User text must not be empty.")

        if self._memory_resolver is not None:
            memory_response = self._memory_resolver.resolve_memory_question(normalized_text)
            if memory_response is not None:
                logger.info("Answered request from local memory")
                return memory_response

        messages = (
            ChatMessage(role="system", content=self._system_prompt),
            ChatMessage(role="user", content=normalized_text),
        )
        logger.info("Sending LLM request: input_characters=%s", len(normalized_text))

        for attempt in range(self._max_retries + 1):
            try:
                response = await self._provider.generate(messages)
                logger.info("Received LLM response: output_characters=%s", len(response))
                return response
            except (ProviderNetworkError, ProviderTimeoutError) as error:
                if attempt == self._max_retries:
                    logger.error("LLM request failed after retries: %s", type(error).__name__)
                    raise
                delay_seconds = self._retry_delay_seconds * (2**attempt)
                logger.warning(
                    "LLM request failed (%s); retrying in %s seconds",
                    type(error).__name__,
                    delay_seconds,
                )
                await asyncio.sleep(delay_seconds)
