"""Explicit coordinate-based mouse automation."""

import logging
import time

import pyautogui


logger = logging.getLogger(__name__)


class MouseAutomation:
    """Move and click only caller-specified screen coordinates."""

    def move(self, x: int, y: int, duration: float = 0.2) -> None:
        """Move to an explicit coordinate."""
        self._validate_position(x, y)
        started_at = time.perf_counter()
        pyautogui.moveTo(x, y, duration=duration)
        logger.info("Moved mouse: x=%s y=%s duration=%.3fs", x, y, time.perf_counter() - started_at)

    def click(self, x: int, y: int) -> None:
        """Single-click an explicit coordinate."""
        self._click(x, y, clicks=1, button="left")

    def double_click(self, x: int, y: int) -> None:
        """Double-click an explicit coordinate."""
        self._click(x, y, clicks=2, button="left")

    def right_click(self, x: int, y: int) -> None:
        """Right-click an explicit coordinate."""
        self._click(x, y, clicks=1, button="right")

    def scroll(self, clicks: int) -> None:
        """Scroll at the current pointer location by an explicit amount."""
        if clicks == 0:
            return
        started_at = time.perf_counter()
        pyautogui.scroll(clicks)
        logger.info("Scrolled mouse: clicks=%s duration=%.3fs", clicks, time.perf_counter() - started_at)

    @staticmethod
    def _validate_position(x: int, y: int) -> None:
        width, height = pyautogui.size()
        if not 0 <= x < width or not 0 <= y < height:
            raise ValueError("Mouse coordinates must be inside the primary screen bounds.")

    def _click(self, x: int, y: int, clicks: int, button: str) -> None:
        self._validate_position(x, y)
        started_at = time.perf_counter()
        pyautogui.click(x=x, y=y, clicks=clicks, button=button)
        logger.info("Clicked mouse: x=%s y=%s clicks=%s button=%s duration=%.3fs", x, y, clicks, button, time.perf_counter() - started_at)
