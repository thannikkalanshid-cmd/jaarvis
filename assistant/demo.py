"""Run the always-listening Jarvis assistant with configured local services."""

import asyncio

from assistant.engine import AssistantEngine, EngineConfig
from brain.llm import AIService, create_llm_provider
from brain.prompts import JARVIS_SYSTEM_PROMPT
from brain.router import IntentRouter
from core.config import get_settings
from core.logging import configure_logging
from intent.executor import IntentExecutor
from listener.continuous import ContinuousListener
from memory.service import MemoryService
from planner.planner import TaskPlanner
from skills.registry import SkillRegistry
from voice.listen import SpeechRecognizer
from voice.speak import SpeechSynthesizer
from wakeword.detector import WakeWordDetector


async def run_demo() -> None:
    """Start Jarvis and keep it active until an activated exit command is heard."""
    settings = get_settings()
    configure_logging(settings)
    memory = MemoryService(settings.memory_database_path)
    recognizer = SpeechRecognizer()
    listener = ContinuousListener(recognizer, WakeWordDetector(settings.wake_word))
    engine = AssistantEngine(
        listener=listener,
        recognizer=recognizer,
        synthesizer=SpeechSynthesizer(),
        ai_service=AIService(
            provider=create_llm_provider(settings),
            system_prompt=JARVIS_SYSTEM_PROMPT,
            memory_resolver=memory,
        ),
        memory=memory,
        router=IntentRouter(),
        executor=IntentExecutor(SkillRegistry()),
        planner=TaskPlanner(),
        config=EngineConfig(
            sleep_timeout_seconds=settings.sleep_timeout_seconds,
            continuous_mode=settings.continuous_mode,
        ),
    )
    await engine.run_forever()


if __name__ == "__main__":
    asyncio.run(run_demo())
