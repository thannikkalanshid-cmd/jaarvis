"""Clipboard operations and explicit paste integration."""

import logging
import time

import pyperclip

from automation.keyboard import KeyboardAutomation


logger = logging.getLogger(__name__)


class ClipboardAutomation:
    """Read, replace, clear, and explicitly paste clipboard contents."""

    def __init__(self, keyboard: KeyboardAutomation | None = None) -> None:
        self._keyboard = keyboard or KeyboardAutomation()

    def copy(self, text: str) -> None:
        """Replace clipboard contents with non-empty text."""
        if not text:
            raise ValueError("Clipboard text must not be empty; use clear instead.")
        started_at = time.perf_counter()
        pyperclip.copy(text)
        logger.info("Copied clipboard text: characters=%s duration=%.3fs", len(text), time.perf_counter() - started_at)

    def paste(self) -> None:
        """Paste the current clipboard contents into the focused application."""
        started_at = time.perf_counter()
        self._keyboard.paste()
        logger.info("Pasted clipboard contents: duration=%.3fs", time.perf_counter() - started_at)

    def read(self) -> str:
        """Return current clipboard text."""
        value = pyperclip.paste()
        logger.info("Read clipboard text: characters=%s", len(value))
        return value

    def clear(self) -> None:
        """Remove all text from the clipboard."""
        pyperclip.copy("")
        logger.info("Cleared clipboard")
