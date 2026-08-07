"""Automatic discovery and selection of Jarvis skills."""

import importlib
import inspect
import logging
import pkgutil
from collections.abc import Iterable

import skills
from brain.router import Intent
from skills.base import BaseSkill, SkillResult


logger = logging.getLogger(__name__)
_EXCLUDED_MODULES = {"base", "registry", "demo"}


class SkillRegistry:
    """Discovers skill modules, registers implementations, and executes matches."""

    def __init__(self, auto_discover: bool = True) -> None:
        self._skills: dict[str, BaseSkill] = {}
        if auto_discover:
            self.discover()

    def discover(self) -> None:
        """Import every skill module so new skill files are discovered automatically."""
        importlib.invalidate_caches()
        for module_info in pkgutil.iter_modules(skills.__path__):
            if module_info.name.startswith("_") or module_info.name in _EXCLUDED_MODULES:
                continue
            module = importlib.import_module(f"{skills.__name__}.{module_info.name}")
            self._register_module_skills(module)
        logger.info("Discovered %s skills", len(self._skills))

    def register(self, skill: BaseSkill) -> None:
        """Register one initialized skill instance by its unique name."""
        if skill.name in self._skills:
            raise ValueError(f"A skill named '{skill.name}' is already registered.")
        self._skills[skill.name] = skill
        logger.info("Registered skill: %s", skill.name)

    def find_matching_skill(self, intent: Intent) -> BaseSkill | None:
        """Return the highest-priority registered skill that can handle *intent*."""
        ordered_skills = sorted(self._skills.values(), key=lambda skill: skill.priority, reverse=True)
        return next((skill for skill in ordered_skills if skill.can_handle(intent)), None)

    def execute(self, intent: Intent) -> SkillResult | None:
        """Execute the best matching skill, returning ``None`` when no skill applies."""
        skill = self.find_matching_skill(intent)
        if skill is None:
            return None
        logger.info("Executing skill: %s", skill.name)
        return skill.execute(intent)

    @property
    def skills(self) -> Iterable[BaseSkill]:
        """Expose registered skills as a read-only iterable."""
        return self._skills.values()

    def _register_module_skills(self, module: object) -> None:
        for _, candidate in inspect.getmembers(module, inspect.isclass):
            if candidate is BaseSkill or not issubclass(candidate, BaseSkill):
                continue
            if candidate.__module__ != module.__name__:
                continue
            self.register(candidate())
