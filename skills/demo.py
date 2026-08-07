"""Manual demonstration of the Milestone 4 skill system."""

import logging

from brain.router import IntentRouter
from core.config import get_settings
from core.logging import configure_logging
from intent.executor import IntentExecutor
from skills.registry import SkillRegistry


logger = logging.getLogger(__name__)

DEMO_REQUESTS = (
    "Open VS Code",
    "Open Chrome",
    "Search Django ORM",
    "Calculate 15*8",
    "Show CPU usage",
    "Run python --version",
)


def run_demo() -> None:
    """Execute representative requests using the complete intent-to-skill flow."""
    configure_logging(get_settings())
    router = IntentRouter()
    executor = IntentExecutor(SkillRegistry())

    for request in DEMO_REQUESTS:
        result = executor.execute(router.route(request))
        logger.info(
            "Demo result: request=%r success=%s message=%s duration=%.3fs",
            request,
            result.success,
            result.message,
            result.execution_time,
        )


if __name__ == "__main__":
    run_demo()
