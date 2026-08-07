"""Explicit, safety-conscious Windows desktop automation services."""

from automation.clipboard import ClipboardAutomation
from automation.desktop import AutomationError, AutomationSafetyError, DesktopAutomation, ProcessInfo
from automation.keyboard import KeyboardAutomation
from automation.mouse import MouseAutomation
from automation.screenshots import ScreenshotAutomation
from automation.windows import WindowAutomation, WindowInfo

__all__ = [
    "AutomationError",
    "AutomationSafetyError",
    "ClipboardAutomation",
    "DesktopAutomation",
    "KeyboardAutomation",
    "MouseAutomation",
    "ProcessInfo",
    "ScreenshotAutomation",
    "WindowAutomation",
    "WindowInfo",
]
