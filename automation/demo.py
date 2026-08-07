"""Manual, explicit demonstration of desktop automation services."""

import logging
import time

from automation.clipboard import ClipboardAutomation
from automation.desktop import DesktopAutomation
from automation.keyboard import KeyboardAutomation
from automation.screenshots import ScreenshotAutomation
from automation.windows import WindowAutomation
from core.config import PROJECT_ROOT, get_settings
from core.logging import configure_logging


logger = logging.getLogger(__name__)


def run_demo() -> None:
    """Open VS Code, type text, capture state, and log observable results."""
    configure_logging(get_settings())
    desktop = DesktopAutomation()
    keyboard = KeyboardAutomation()
    clipboard = ClipboardAutomation(keyboard)

    desktop.open_application("code")
    time.sleep(2)
    keyboard.type_text("Hello Jarvis")

    screenshot = ScreenshotAutomation(PROJECT_ROOT / "screenshots").capture_full_screen()
    clipboard.copy("Hello Jarvis")
    logger.info("Clipboard content: %s", clipboard.read())
    logger.info("Screenshot saved: %s", screenshot)
    logger.info("Active window: %s", WindowAutomation().get_active_window())
    logger.info("Running process count: %s", len(desktop.list_running_processes()))


if __name__ == "__main__":
    run_demo()
