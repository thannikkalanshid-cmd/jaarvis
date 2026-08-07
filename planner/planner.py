"""Deterministic, non-executing task planning for complex requests."""

import logging
import time
from dataclasses import dataclass


logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class PlanStep:
    """One ordered action proposed by a plan."""

    order: int
    title: str
    description: str


@dataclass(frozen=True, slots=True)
class Plan:
    """A request decomposition that has no execution side effects."""

    request: str
    steps: tuple[PlanStep, ...]


class TaskPlanner:
    """Create transparent plans from a request without carrying out any step."""

    def create_plan(self, request: str) -> Plan:
        """Break *request* into ordered proposed steps."""
        started_at = time.perf_counter()
        normalized_request = request.strip()
        if not normalized_request:
            raise ValueError("A request is required to create a plan.")

        if "django project" in normalized_request.lower() and "vs code" in normalized_request.lower():
            steps = (
                PlanStep(1, "Create project", "Create the Django project with the requested name."),
                PlanStep(2, "Open folder", "Locate and prepare the new project folder."),
                PlanStep(3, "Launch VS Code", "Open the project folder in Visual Studio Code."),
            )
        else:
            steps = (
                PlanStep(1, "Clarify requirements", "Confirm the desired outcome and constraints."),
                PlanStep(2, "Prepare workspace", "Identify required tools, files, and dependencies."),
                PlanStep(3, "Complete request", normalized_request),
                PlanStep(4, "Verify outcome", "Check that the requested result meets the requirements."),
            )
        logger.info(
            "Created plan: step_count=%s duration=%.3fs",
            len(steps),
            time.perf_counter() - started_at,
        )
        return Plan(request=normalized_request, steps=steps)
