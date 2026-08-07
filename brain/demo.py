"""Interactive keyboard-to-LLM demo for the Jarvis AI brain."""

import asyncio
import logging

from brain.llm import AIService, BrainError, create_llm_provider
from brain.prompts import JARVIS_SYSTEM_PROMPT
from core.config import get_settings
from core.logging import configure_logging
from memory.service import MemoryService


logger = logging.getLogger(__name__)


async def run_demo() -> None:
    """Read one keyboard prompt and log the configured provider's response."""
    settings = get_settings()
    configure_logging(settings)
    logger.info("Jarvis AI demo ready. Enter a message:")
    user_text = input()

    try:
        service = AIService(
            provider=create_llm_provider(settings),
            system_prompt=JARVIS_SYSTEM_PROMPT,
            memory_resolver=MemoryService(settings.memory_database_path),
        )
        response = await service.respond(user_text)
    except (BrainError, ValueError) as error:
        logger.error("Jarvis could not complete the request: %s", error)
        return

    logger.info("Jarvis response: %s", response)


if __name__ == "__main__":
    asyncio.run(run_demo())
