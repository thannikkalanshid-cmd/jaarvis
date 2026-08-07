"""Execute classified intents through the discovered skill registry."""

import logging
import time
from dataclasses import dataclass
from typing import Any

from brain.router import Intent
from skills.registry import SkillRegistry


logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ExecutionResult:
    """Structured outcome for one complete intent-execution attempt."""

    success: bool
    message: str
    data: dict[str, Any]
    execution_time: float


class IntentExecutor:
    """Select and run one skill for an intent while measuring its execution time."""

    def __init__(self, registry: SkillRegistry) -> None:
        self._registry = registry

    def execute(self, intent: Intent) -> ExecutionResult:
        """Find a skill, execute it, and return a complete structured result."""
        started_at = time.perf_counter()
        skill = self._registry.find_matching_skill(intent)
        if skill is None:
            return ExecutionResult(
                success=False,
                message="I do not have a skill that can handle that request.",
                data={},
                execution_time=time.perf_counter() - started_at,
            )

        logger.info("Intent execution started: skill=%s text=%r", skill.name, intent.text)
        try:
            result = skill.execute(intent)
        except Exception:
            execution_time = time.perf_counter() - started_at
            logger.exception("Intent execution failed: skill=%s duration=%.3fs", skill.name, execution_time)
            return ExecutionResult(
                success=False,
                message="The requested action failed unexpectedly.",
                data={"skill": skill.name},
                execution_time=execution_time,
            )

        execution_time = time.perf_counter() - started_at
        logger.info(
            "Intent execution completed: skill=%s success=%s duration=%.3fs",
            skill.name,
            result.success,
            execution_time,
        )
        return ExecutionResult(
            success=result.success,
            message=result.message,
            data={"skill": skill.name, **result.data},
            execution_time=execution_time,
        )
