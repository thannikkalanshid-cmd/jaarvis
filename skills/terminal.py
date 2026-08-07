"""Skill for running a narrow allowlist of non-destructive terminal commands."""

import logging

from automation.desktop import AutomationError, DesktopAutomation
from brain.router import Intent
from skills.base import BaseSkill, SkillResult


logger = logging.getLogger(__name__)


class TerminalSkill(BaseSkill):
    """Run only explicitly permitted, read-only diagnostic commands."""

    priority = 70
    _COMMANDS = {"python --version", "git --version", "dir"}
    _BLOCKED_TOKENS = ("format", "shutdown", "del ", "rd /s", "rmdir /s", "erase ")

    def __init__(self, desktop: DesktopAutomation | None = None) -> None:
        self._desktop = desktop or DesktopAutomation()

    @property
    def name(self) -> str:
        return "terminal"

    @property
    def description(self) -> str:
        return "Run a restricted allowlist of safe terminal diagnostic commands."

    def can_handle(self, intent: Intent) -> bool:
        text = self._extract_command(intent.text).lower()
        return text in self._COMMANDS or any(token in intent.text.lower() for token in self._BLOCKED_TOKENS)

    def execute(self, intent: Intent) -> SkillResult:
        command = self._extract_command(intent.text).lower()
        if any(token in command for token in self._BLOCKED_TOKENS):
            logger.warning("Blocked destructive terminal command request")
            return SkillResult(False, "That terminal command is blocked for safety.")
        if command not in self._COMMANDS:
            return SkillResult(False, "That terminal command is not in the safe allowlist.")

        try:
            completed = self._desktop.run_safe_terminal_command(command)
        except AutomationError:
            logger.exception("Safe terminal command failed: %s", command)
            return SkillResult(False, "The terminal command could not be completed.")

        output = (completed.stdout or completed.stderr).strip()
        if completed.returncode != 0:
            logger.warning("Terminal command returned %s: %s", completed.returncode, command)
            return SkillResult(False, output or "The terminal command returned an error.")
        logger.info("Terminal command completed: %s", command)
        return SkillResult(True, output or "Command completed.", {"command": command, "output": output})

    @staticmethod
    def _extract_command(text: str) -> str:
        normalized_text = text.strip()
        for prefix in ("run ", "execute ", "terminal "):
            if normalized_text.lower().startswith(prefix):
                return normalized_text[len(prefix) :].strip()
        return normalized_text
