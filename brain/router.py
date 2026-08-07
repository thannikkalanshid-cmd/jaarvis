"""Deterministic classification of user input into high-level intents."""

from dataclasses import dataclass
from enum import StrEnum


class IntentType(StrEnum):
    """Intent categories supported by the current command router."""

    GENERAL_CHAT = "general_chat"
    DESKTOP_COMMAND = "desktop_command"
    BROWSER_COMMAND = "browser_command"
    CODING_HELP = "coding_help"
    SYSTEM_QUESTION = "system_question"
    REMEMBER = "remember"
    NOTE = "note"
    TASK = "task"
    PREFERENCE = "preference"
    PLAN = "plan"


@dataclass(frozen=True, slots=True)
class Intent:
    """Classification result used by future command orchestration."""

    kind: IntentType
    confidence: float
    text: str


class IntentRouter:
    """Classify text with transparent keyword rules and no side effects."""

    _BROWSER_KEYWORDS = ("browser", "website", "web page", "search the web", "google")
    _DESKTOP_KEYWORDS = ("open ", "close ", "launch ", "start ", "desktop", "application")
    _CODING_KEYWORDS = ("code", "python", "debug", "function", "error", "programming")
    _SYSTEM_KEYWORDS = ("system", "cpu", "memory", "disk", "windows version", "battery")
    _REMEMBER_KEYWORDS = ("remember",)
    _NOTE_KEYWORDS = ("note", "notes")
    _TASK_KEYWORDS = ("task", "tasks", "to-do", "todo")
    _PREFERENCE_KEYWORDS = ("my name", "preferred", "preference", "working on")
    _PLAN_KEYWORDS = ("plan", "steps to", "break down")

    def route(self, user_text: str) -> Intent:
        """Return one intent for non-empty user text without executing anything."""
        normalized_text = user_text.strip().lower()
        if not normalized_text:
            return Intent(kind=IntentType.GENERAL_CHAT, confidence=0.0, text="")
        if self._contains_keyword(normalized_text, self._REMEMBER_KEYWORDS):
            return Intent(kind=IntentType.REMEMBER, confidence=0.9, text=user_text.strip())
        if self._contains_keyword(normalized_text, self._PLAN_KEYWORDS):
            return Intent(kind=IntentType.PLAN, confidence=0.85, text=user_text.strip())
        if self._contains_keyword(normalized_text, self._TASK_KEYWORDS):
            return Intent(kind=IntentType.TASK, confidence=0.85, text=user_text.strip())
        if self._contains_keyword(normalized_text, self._NOTE_KEYWORDS):
            return Intent(kind=IntentType.NOTE, confidence=0.8, text=user_text.strip())
        if self._contains_keyword(normalized_text, self._PREFERENCE_KEYWORDS):
            return Intent(kind=IntentType.PREFERENCE, confidence=0.8, text=user_text.strip())
        if self._contains_keyword(normalized_text, self._BROWSER_KEYWORDS):
            return Intent(kind=IntentType.BROWSER_COMMAND, confidence=0.85, text=user_text.strip())
        if self._contains_keyword(normalized_text, self._CODING_KEYWORDS):
            return Intent(kind=IntentType.CODING_HELP, confidence=0.8, text=user_text.strip())
        if self._contains_keyword(normalized_text, self._SYSTEM_KEYWORDS):
            return Intent(kind=IntentType.SYSTEM_QUESTION, confidence=0.8, text=user_text.strip())
        if self._contains_keyword(normalized_text, self._DESKTOP_KEYWORDS):
            return Intent(kind=IntentType.DESKTOP_COMMAND, confidence=0.75, text=user_text.strip())
        return Intent(kind=IntentType.GENERAL_CHAT, confidence=0.6, text=user_text.strip())

    @staticmethod
    def _contains_keyword(text: str, keywords: tuple[str, ...]) -> bool:
        return any(keyword in text for keyword in keywords)
