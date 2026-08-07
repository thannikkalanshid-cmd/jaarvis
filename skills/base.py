"""Common contracts for executable Jarvis skills."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from brain.router import Intent


@dataclass(frozen=True, slots=True)
class SkillResult:
    """A structured, serializable outcome returned by a skill."""

    success: bool
    message: str
    data: dict[str, Any] = field(default_factory=dict)


class BaseSkill(ABC):
    """Contract that every discoverable Jarvis skill must implement."""

    priority: int = 0

    @property
    @abstractmethod
    def name(self) -> str:
        """Return a stable, unique identifier for this skill."""

    @property
    @abstractmethod
    def description(self) -> str:
        """Explain the user-facing capability of this skill."""

    @abstractmethod
    def can_handle(self, intent: Intent) -> bool:
        """Return whether this skill supports the supplied intent."""

    @abstractmethod
    def execute(self, intent: Intent) -> SkillResult:
        """Execute the supplied intent without delegating to other skills."""
