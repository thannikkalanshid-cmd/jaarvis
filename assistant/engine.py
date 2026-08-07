"""Stateful coordinator for continuous wake-word-gated Jarvis interactions."""

import asyncio
import logging
import time
from dataclasses import dataclass

from brain.llm import AIService, BrainError
from brain.router import IntentRouter, IntentType
from intent.executor import IntentExecutor
from listener.continuous import ContinuousListener, ListenerEvent
from memory.service import MemoryService
from planner.planner import TaskPlanner
from voice.contracts import SilenceDetectedError, SpeechRecognitionEngine, SpeechSynthesisEngine, VoiceError

from assistant.session import AssistantSession, AssistantState


logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class EngineConfig:
    """Runtime controls for continuous assistant behavior."""

    sleep_timeout_seconds: int = 300
    continuous_mode: bool = True


class AssistantEngine:
    """Coordinate all Jarvis services after explicit wake-word activation."""

    _EXIT_PHRASES = {"exit jarvis", "quit jarvis", "exit"}
    _CANCEL_PHRASES = {"cancel", "stop", "cancel command"}
    _STOP_LISTENING_PHRASES = {"stop listening"}
    _SLEEP_PHRASES = {"go to sleep", "sleep"}
    _WAKE_PHRASES = {"wake up", "wake"}

    def __init__(
        self,
        listener: ContinuousListener,
        recognizer: SpeechRecognitionEngine,
        synthesizer: SpeechSynthesisEngine,
        ai_service: AIService,
        memory: MemoryService,
        router: IntentRouter,
        executor: IntentExecutor,
        planner: TaskPlanner,
        config: EngineConfig | None = None,
    ) -> None:
        self._listener = listener
        self._recognizer = recognizer
        self._synthesizer = synthesizer
        self._ai_service = ai_service
        self._memory = memory
        self._router = router
        self._executor = executor
        self._planner = planner
        self._config = config or EngineConfig()
        self._session = AssistantSession()
        self._running = False
        self._sleeping = False
        self._last_activity = time.monotonic()

    @property
    def session(self) -> AssistantSession:
        """Expose the current session for read-only inspection by callers."""
        return self._session

    async def run_forever(self) -> None:
        """Wait for wake activations and process commands until explicitly stopped."""
        self._running = True
        self._listener.resume()
        self._set_state(AssistantState.IDLE)
        logger.info("Assistant engine started: conversation_id=%s", self._session.conversation_id)
        while self._running:
            event = await asyncio.to_thread(self._listener.next_activation)
            if not self._running:
                break
            if event is None:
                continue
            await self.handle_activation(event)
            if not self._config.continuous_mode:
                self.stop()
        self._set_state(AssistantState.STOPPED)
        logger.info("Assistant engine stopped: duration_seconds=%.3f", self._session_duration())

    async def handle_activation(self, event: ListenerEvent) -> None:
        """Handle a wake activation and optional command without bypassing safety."""
        if self._is_sleep_timeout_elapsed():
            self._sleeping = True
            self._set_state(AssistantState.SLEEPING)
        self._last_activity = time.monotonic()
        self._set_state(AssistantState.WAKE_WORD)

        command = event.command
        if command is None:
            self._set_state(AssistantState.LISTENING)
            try:
                await self._speak("Yes?")
                command = await asyncio.to_thread(self._recognizer.listen)
            except SilenceDetectedError:
                self._set_state(AssistantState.IDLE)
                return
            except VoiceError:
                logger.exception("Follow-up voice capture failed")
                self._set_state(AssistantState.IDLE)
                return
        await self.handle_command(command)

    async def handle_command(self, command: str) -> None:
        """Process one explicitly activated command through controls, skills, or AI."""
        normalized_command = command.strip()
        if not normalized_command:
            self._set_state(AssistantState.IDLE)
            return
        normalized_lower = normalized_command.casefold()

        if normalized_lower in self._EXIT_PHRASES:
            await self._respond("Goodbye.")
            self.stop()
            return
        if normalized_lower in self._STOP_LISTENING_PHRASES:
            await self._respond("Stopping continuous listening.")
            self.stop()
            return
        if normalized_lower in self._CANCEL_PHRASES:
            await self._respond("Cancelled.")
            return
        if normalized_lower in self._SLEEP_PHRASES:
            self._sleeping = True
            await self._respond("Going to sleep. Say the wake word followed by wake up when you need me.")
            return
        if self._sleeping and normalized_lower not in self._WAKE_PHRASES:
            await self._respond("I am sleeping. Say wake up after the wake word to continue.")
            return
        if normalized_lower in self._WAKE_PHRASES:
            self._sleeping = False
            await self._respond("I am awake.")
            return

        self._session.record_command(normalized_command)
        intent = self._router.route(normalized_command)
        if intent.kind is IntentType.PLAN:
            self._set_state(AssistantState.THINKING)
            plan = self._planner.create_plan(normalized_command)
            response = "Plan: " + " ".join(f"{step.order}. {step.title}." for step in plan.steps)
            await self._finalize_response(normalized_command, response)
            return

        self._set_state(AssistantState.EXECUTING)
        execution = self._executor.execute(intent)
        if execution.data.get("skill"):
            await self._finalize_response(normalized_command, execution.message)
            return

        self._set_state(AssistantState.THINKING)
        try:
            response = await self._ai_service.respond(normalized_command)
        except (BrainError, ValueError):
            logger.exception("Assistant AI response failed")
            response = "I could not complete that request right now."
        await self._finalize_response(normalized_command, response)

    def stop(self) -> None:
        """Stop future wake listening after the active recognition call completes."""
        self._running = False
        self._listener.stop()

    async def _finalize_response(self, command: str, response: str) -> None:
        self._memory.conversations.save_conversation(command, response)
        await self._respond(response)

    async def _respond(self, response: str) -> None:
        await self._speak(response)
        if self._running:
            self._set_state(AssistantState.IDLE)

    async def _speak(self, text: str) -> None:
        self._set_state(AssistantState.SPEAKING)
        try:
            await self._synthesizer.speak(text)
        except VoiceError:
            logger.exception("Assistant speech synthesis failed")

    def _set_state(self, state: AssistantState) -> None:
        self._session.transition_to(state)
        logger.info("Assistant state changed: state=%s", state)

    def _is_sleep_timeout_elapsed(self) -> bool:
        return time.monotonic() - self._last_activity >= self._config.sleep_timeout_seconds

    def _session_duration(self) -> float:
        return (time.time() - self._session.started_at.timestamp())
