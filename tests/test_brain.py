"""Offline unit tests for AI-brain routing and retry behavior."""

import asyncio
from collections.abc import Sequence

from brain.llm import AIService, ChatMessage, LLMProvider, ProviderNetworkError
from brain.router import IntentRouter, IntentType


class FakeProvider(LLMProvider):
    """Provider double that returns configured values in sequence."""

    def __init__(self, outcomes: list[str | Exception]) -> None:
        self._outcomes = outcomes
        self.calls = 0

    async def generate(self, messages: Sequence[ChatMessage]) -> str:
        self.calls += 1
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def test_router_classifies_browser_command() -> None:
    """Browser requests are classified without executing a browser action."""
    intent = IntentRouter().route("Search the web for FastAPI documentation")

    assert intent.kind is IntentType.BROWSER_COMMAND


def test_ai_service_retries_transient_network_failure() -> None:
    """Transient provider failures are retried before a response is returned."""
    provider = FakeProvider([ProviderNetworkError("offline"), "Recovered response"])
    service = AIService(
        provider,
        system_prompt="System",
        max_retries=1,
        retry_delay_seconds=0,
    )

    response = asyncio.run(service.respond("Hello"))

    assert response == "Recovered response"
    assert provider.calls == 2


def test_ai_service_uses_memory_before_provider() -> None:
    """A local-memory answer bypasses the external LLM provider."""
    provider = FakeProvider(["Provider response"])
    service = AIService(
        provider,
        system_prompt="System",
        memory_resolver=NameMemoryResolver(),
    )

    response = asyncio.run(service.respond("What is my name?"))

    assert response == "Your name is Alex."
    assert provider.calls == 0


class NameMemoryResolver:
    """Simple local-memory test double."""

    def resolve_memory_question(self, user_text: str) -> str | None:
        return "Your name is Alex." if "my name" in user_text.lower() else None
