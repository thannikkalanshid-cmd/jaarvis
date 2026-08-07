"""Task domain model persisted by the memory repository."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class TaskPriority(StrEnum):
    """Supported task priorities."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True, slots=True)
class Task:
    """A durable user task tracked independently from execution plans."""

    id: int
    title: str
    description: str
    completed: bool
    priority: TaskPriority
    created_at: datetime
    updated_at: datetime
