"""Skill for launching explicitly supported Windows applications."""

import logging

from automation.desktop import AutomationError, DesktopAutomation
from brain.router import Intent, IntentType
from skills.base import BaseSkill, SkillResult


logger = logging.getLogger(__name__)


class OpenApplicationSkill(BaseSkill):
    """Launch a small allowlist of common desktop applications."""

    priority = 80
    _APPLICATIONS = {
        "vs code": ("code", "Visual Studio Code"),
        "visual studio code": ("code", "Visual Studio Code"),
        "chrome": ("chrome", "Google Chrome"),
        "notepad": ("notepad", "Notepad"),
        "calculator": ("calc", "Calculator"),
        "file explorer": ("explorer", "File Explorer"),
        "explorer": ("explorer", "File Explorer"),
    }

    def __init__(self, desktop: DesktopAutomation | None = None) -> None:
        self._desktop = desktop or DesktopAutomation()

    @property
    def name(self) -> str:
        return "open_application"

    @property
    def description(self) -> str:
        return "Open supported Windows applications."

    def can_handle(self, intent: Intent) -> bool:
        text = intent.text.lower()
        return (
            intent.kind is IntentType.DESKTOP_COMMAND
            and any(text.startswith(prefix) for prefix in ("open ", "launch ", "start "))
            and any(application in text for application in self._APPLICATIONS)
        )

    def execute(self, intent: Intent) -> SkillResult:
        text = intent.text.lower()
        executable, application_name = next(
            value for application, value in self._APPLICATIONS.items() if application in text
        )
        try:
            process_id = self._desktop.open_application(executable)
        except AutomationError:
            logger.exception("Failed to open application: %s", application_name)
            return SkillResult(False, f"Unable to open {application_name}.")

        logger.info("Opened application: %s", application_name)
        return SkillResult(True, f"Opened {application_name}.", {"application": application_name, "pid": process_id})
