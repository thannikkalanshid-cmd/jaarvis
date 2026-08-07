"""Unit tests for non-executing task planning."""

from planner.planner import TaskPlanner


def test_django_vscode_request_generates_expected_steps() -> None:
    """The documented Django request produces a clear three-step plan."""
    plan = TaskPlanner().create_plan("Create a Django project and open it in VS Code.")

    assert [step.title for step in plan.steps] == ["Create project", "Open folder", "Launch VS Code"]
