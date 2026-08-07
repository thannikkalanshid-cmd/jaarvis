"""Skill for collecting local operating system information."""

import logging
import platform
import sys
from pathlib import Path

import psutil

from brain.router import Intent, IntentType
from skills.base import BaseSkill, SkillResult


logger = logging.getLogger(__name__)


class SystemInformationSkill(BaseSkill):
    """Report local CPU, memory, storage, and platform information."""

    priority = 65
    _KEYWORDS = ("cpu", "ram", "memory", "disk", "system", "operating system", "python version")

    @property
    def name(self) -> str:
        return "system_information"

    @property
    def description(self) -> str:
        return "Report CPU, RAM, disk, operating system, and Python information."

    def can_handle(self, intent: Intent) -> bool:
        return intent.kind is IntentType.SYSTEM_QUESTION or any(
            keyword in intent.text.lower() for keyword in self._KEYWORDS
        )

    def execute(self, intent: Intent) -> SkillResult:
        disk_root = Path.home().anchor or "/"
        disk = psutil.disk_usage(disk_root)
        data = {
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "ram_percent": psutil.virtual_memory().percent,
            "disk_percent": disk.percent,
            "operating_system": platform.platform(),
            "python_version": platform.python_version(),
        }
        logger.info("Collected system information")
        message = (
            f"CPU: {data['cpu_percent']}%, RAM: {data['ram_percent']}%, "
            f"Disk: {data['disk_percent']}%."
        )
        return SkillResult(True, message, data)
