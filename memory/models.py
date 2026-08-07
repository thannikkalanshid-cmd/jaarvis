"""Immutable domain records used by the memory subsystem."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ConversationRecord:
    """One user-assistant exchange stored in conversation history."""

    id: int
    user_message: str
    assistant_response: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class Note:
    """A user-owned note with timestamps for auditing and ordering."""

    id: int
    title: str
    content: str
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class Preference:
    """A named user preference stored as a string value."""

    key: str
    value: str
    updated_at: datetime
