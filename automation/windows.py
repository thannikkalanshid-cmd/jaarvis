"""Window enumeration and state changes for explicit window titles."""

import logging
import time
from dataclasses import dataclass

import pygetwindow as gw

from automation.desktop import AutomationError


logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class WindowInfo:
    """Safe window metadata exposed to automation callers."""

    title: str
    is_active: bool
    is_minimized: bool


class WindowAutomation:
    """Inspect and manipulate windows selected by exact visible title."""

    def list_open_windows(self) -> list[WindowInfo]:
        """List titled desktop windows."""
        windows = [
            WindowInfo(window.title, window.isActive, window.isMinimized)
            for window in gw.getAllWindows()
            if window.title.strip()
        ]
        logger.info("Listed open windows: count=%s", len(windows))
        return windows

    def get_active_window(self) -> WindowInfo | None:
        """Return current active window metadata, if any."""
        window = gw.getActiveWindow()
        if window is None or not window.title.strip():
            return None
        return WindowInfo(window.title, window.isActive, window.isMinimized)

    def bring_to_front(self, title: str) -> None:
        """Activate exactly one window matched by its full title."""
        self._window_for_title(title).activate()
        logger.info("Activated window: title=%s", title)

    def switch_window(self, title: str) -> None:
        """Switch focus to an explicitly titled window."""
        self.bring_to_front(title)

    def minimize(self, title: str) -> None:
        """Minimize an explicitly titled window."""
        self._window_for_title(title).minimize()
        logger.info("Minimized window: title=%s", title)

    def maximize(self, title: str) -> None:
        """Maximize an explicitly titled window."""
        self._window_for_title(title).maximize()
        logger.info("Maximized window: title=%s", title)

    def restore(self, title: str) -> None:
        """Restore an explicitly titled window."""
        self._window_for_title(title).restore()
        logger.info("Restored window: title=%s", title)

    @staticmethod
    def _window_for_title(title: str):
        matches = [window for window in gw.getWindowsWithTitle(title) if window.title == title]
        if len(matches) != 1:
            raise AutomationError(f"Expected exactly one window titled '{title}', found {len(matches)}.")
        return matches[0]
