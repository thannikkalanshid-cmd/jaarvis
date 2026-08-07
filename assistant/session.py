"""Runtime session state for a continuous Jarvis interaction."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4


class AssistantState(StrEnum):
    """Observable states in the assistant interaction lifecycle."""

    IDLE = "idle"
    WAKE_WORD = "wake_word"
    LISTENING = "listening"
    THINKING = "thinking"
    EXECUTING = "executing"
    SPEAKING = "speaking"
    SLEEPING = "sleeping"
    STOPPED = "stopped"


@dataclass(slots=True)
class AssistantSession:
    """Mutable state owned by one running assistant engine instance."""

    conversation_id: UUID = field(default_factory=uuid4)
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    current_state: AssistantState = AssistantState.IDLE
    commands_executed: list[str] = field(default_factory=list)

    @property
    def execution_count(self) -> int:
        """Return the number of commands completed during this session."""
        return len(self.commands_executed)

    def transition_to(self, state: AssistantState) -> None:
        """Update the session's visible assistant state."""
        self.current_state = state

    def record_command(self, command: str) -> None:
        """Record an explicitly activated command."""
        self.commands_executed.append(command)
