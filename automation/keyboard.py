"""Explicit keyboard automation with restricted unsafe key combinations."""

import logging
import time

import pyautogui

from automation.desktop import AutomationSafetyError


logger = logging.getLogger(__name__)
_BLOCKED_HOTKEYS = {("ctrl", "alt", "delete")}


class KeyboardAutomation:
    """Type text and send only explicitly requested keyboard input."""

    def type_text(self, text: str, interval: float = 0.01) -> None:
        """Type non-empty text into the currently focused application."""
        if not text:
            raise ValueError("Text to type must not be empty.")
        started_at = time.perf_counter()
        pyautogui.write(text, interval=interval)
        logger.info("Typed text: characters=%s duration=%.3fs", len(text), time.perf_counter() - started_at)

    def press_key(self, key: str) -> None:
        """Press one named key in the currently focused application."""
        started_at = time.perf_counter()
        pyautogui.press(key)
        logger.info("Pressed key: key=%s duration=%.3fs", key, time.perf_counter() - started_at)

    def hotkey(self, *keys: str) -> None:
        """Send an explicit key combination except Ctrl+Alt+Delete."""
        normalized_keys = tuple(key.lower().strip() for key in keys)
        if normalized_keys in _BLOCKED_HOTKEYS:
            raise AutomationSafetyError("Ctrl+Alt+Delete is not supported by Jarvis automation.")
        if not normalized_keys:
            raise ValueError("At least one hotkey is required.")
        started_at = time.perf_counter()
        pyautogui.hotkey(*normalized_keys)
        logger.info("Pressed hotkey: keys=%s duration=%.3fs", "+".join(normalized_keys), time.perf_counter() - started_at)

    def copy(self) -> None:
        """Send the standard Windows copy shortcut."""
        self.hotkey("ctrl", "c")

    def paste(self) -> None:
        """Send the standard Windows paste shortcut."""
        self.hotkey("ctrl", "v")

    def open_task_manager(self) -> None:
        """Send the standard Task Manager shortcut."""
        self.hotkey("ctrl", "shift", "esc")
